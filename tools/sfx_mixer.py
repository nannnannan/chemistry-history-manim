# -*- coding: utf-8 -*-
"""sfx_mixer.py — V3 音轨总装：BGM 过门 + 代码拟音 + 侧链闪避 + 软限幅。

  1. 拟音落点：读 $CHEM_SFX_DIR/<Scene>.json（渲染时由 common.cue() 自动写出），
     按 trim_map（静帧压缩）与每幕两段提速映射到成片时间轴。
  2. BGM：三段配乐依次排布；交界处对上一段尾部做「低通收拢 + 淡出」，
     并叠加 Riser（收在切点）与 Drop（落在切点）。
  3. 闪避：SFX 总线的包络驱动 BGM 增益（侧链感，深度约 -3.5 dB，释放约 180 ms）。
  4. 软限幅后写出 $CHEM_BUILD_DIR/edit/audio_v3.wav（最终响度由 make_science_cut 的 loudnorm 规范化）。

用法（模块）：
    import sfx_mixer
    cues = sfx_mixer.collect_cues(plans, trim_map)   # [(片内时间, 名称, 增益, 片段键, 原始 cue)]
    wav  = sfx_mixer.build_audio(plans, trim_map, total_len)

独立运行：python tools/sfx_mixer.py   # 只生成音轨并打印拟音落点表
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ffmpeg_path import FFMPEG  # noqa: E402
import v3_config as C  # noqa: E402
import sfx_synth  # noqa: E402
from make_science_cut import map_time, map_trim, resolve_part_media  # noqa: E402

SR = sfx_synth.SR
SFX_BUS_GAIN = 0.85  # 拟音总线增益
DUCK_DEPTH = 0.40  # 闪避深度（约 -4.4 dB）
DUCK_THRESHOLD = 0.22  # 触发闪避的拟音包络阈值
RISER_LEN = {1: 3.2, 2: 5.33}  # 第 1、2 个配乐交界处 Riser 的时长（秒）


def load_audio(path: Path) -> np.ndarray:
    """用 ffmpeg 解码为 48 kHz 立体声 float32。"""
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def collect_cues(plans: list, trim_map: dict) -> list:
    """把各幕的 SFX 事件映射到成片时间轴。"""
    offset = 0.0
    cues = []
    for part, plan in plans:
        span = plan[-1]["end"] - plan[0]["start"]
        # 配乐时间 → 片内时间：减去本段配乐起点（如 part2 从 2.66s 起用）
        base = offset - float(plan[0]["start"])
        for p in plan:
            scene = C.CLIPS[p["key"]]["scene"]
            f = C.SFX_DIR / f"{scene}.json"
            if not f.exists():
                continue
            segs = trim_map[p["key"]]["keep_segments"]
            for c in json.loads(f.read_text(encoding="utf-8")):
                tt = map_trim(segs, float(c["t"]))
                film_t = map_time(p, tt) + base
                cues.append((film_t, c["name"], float(c.get("gain", 1.0)), p["key"], c))
        offset += span
    cues.sort(key=lambda x: x[0])
    return cues


def _place(buf: np.ndarray, snd: np.ndarray, t: float, gain: float = 1.0) -> None:
    i0 = int(round(t * SR))
    if i0 < 0:
        snd = snd[-i0:]
        i0 = 0
    n = min(len(snd), len(buf) - i0)
    if n > 0:
        buf[i0 : i0 + n] += snd[:n] * gain


def _lowpass_sweep(x: np.ndarray, f_start: float = 18000.0, f_end: float = 500.0) -> np.ndarray:
    """低通收拢：截止频率随时间从 f_start 指数降到 f_end（分块滤波 + 5 ms 平滑）。"""
    n = len(x)
    blocks = 24
    edges = np.linspace(0, n, blocks + 1).astype(int)
    out = np.zeros_like(x)
    for b in range(blocks):
        a, e = int(edges[b]), int(edges[b + 1])
        u = (b + 0.5) / blocks
        fc = f_start * (f_end / f_start) ** u
        sos = signal.butter(2, min(fc, 0.45 * SR), "low", fs=SR, output="sos")
        pad = int(min(2048, a, n - e))
        seg = x[max(0, a - pad) : min(n, e + pad)]
        y = signal.sosfilt(sos, seg, axis=0)
        out[a:e] = y[pad : pad + (e - a)]
    k = int(0.005 * SR)
    kernel = np.ones(k) / k
    return np.stack([np.convolve(out[:, c], kernel, mode="same") for c in range(2)], axis=1).astype(
        np.float32
    )


def build_bgm(plans: list, total_len: float) -> tuple[np.ndarray, list]:
    """三段配乐排布 + 交界处的低通收拢。返回 (bgm, 各段结束的片内时间)。"""
    n = int((total_len + 1.0) * SR)
    bgm = np.zeros((n, 2), dtype=np.float32)
    junctions = []
    offset = 0.0
    for part, plan in plans:
        song_path, _ = resolve_part_media(part)
        x = load_audio(song_path)
        start = float(plan[0]["start"])
        x = x[int(start * SR) :]
        span = plan[-1]["end"] - plan[0]["start"]
        x = x[: int(span * SR)]
        i0 = int(offset * SR)
        m = min(len(x), n - i0)
        bgm[i0 : i0 + m] = x[:m]
        k = int(0.01 * SR)
        bgm[i0 : i0 + k] *= np.linspace(0.0, 1.0, k)[:, None]  # 10 ms 淡入防爆音
        offset += span
        junctions.append(offset)
    for j, t_j in enumerate(junctions[:-1]):
        i1 = int(t_j * SR)
        length = RISER_LEN.get(j + 1, 3.2)
        i0 = max(0, i1 - int(length * SR))
        seg = _lowpass_sweep(bgm[i0:i1].copy())
        fade = int(0.5 * SR)
        seg[-fade:] *= np.linspace(1.0, 0.0, fade)[:, None]
        bgm[i0:i1] = seg
    tail = int(1.2 * SR)
    end = int(total_len * SR)
    bgm[end - tail : end] *= np.linspace(1.0, 0.0, tail)[:, None]
    return bgm, junctions


def _soft_limit(x: np.ndarray, threshold: float = 0.85) -> np.ndarray:
    """软限幅：阈值以下线性，以上按 tanh 压到 1.0 以内。"""
    ax = np.abs(x)
    over = ax > threshold
    y = x.copy()
    y[over] = np.sign(x[over]) * (
        threshold + (1.0 - threshold) * np.tanh((ax[over] - threshold) / (1.0 - threshold))
    )
    return y


def build_audio(plans: list, trim_map: dict, total_len: float) -> Path:
    """生成总音轨（BGM + 拟音 + 过门 + 闪避 + 软限幅），返回 wav 路径。"""
    n = int((total_len + 1.0) * SR)
    sfx = np.zeros((n, 2), dtype=np.float32)
    cues = collect_cues(plans, trim_map)
    for t, name, gain, _key, meta in cues:
        try:
            snd = sfx_synth.render(
                name, **{k: v for k, v in meta.items() if k not in ("scene", "t", "name", "gain")}
            )
        except KeyError:
            print(f"  [sfx] 跳过未知音效 {name}")
            continue
        _place(sfx, snd, t, gain * sfx_synth.DEFAULT_GAIN.get(name, 0.5))
    bgm, junctions = build_bgm(plans, total_len)
    for j, t_j in enumerate(junctions[:-1]):
        length = RISER_LEN.get(j + 1, 3.2)
        _place(sfx, sfx_synth.render("riser", dur=length), t_j - length, 0.55)
        _place(sfx, sfx_synth.render("boom", dur=2.0), t_j, 0.75)
    env = np.abs(sfx).max(axis=1)
    env = maximum_filter1d(env, size=int(0.012 * SR))
    a = float(np.exp(-1.0 / (0.18 * SR)))
    env = signal.lfilter([1.0 - a], [1.0, -a], env)
    duck = np.clip(env / DUCK_THRESHOLD, 0.0, 1.0) * DUCK_DEPTH
    mix = bgm * (1.0 - duck)[:, None] + sfx * SFX_BUS_GAIN
    mix = _soft_limit(mix)[: int(total_len * SR)]
    peak = float(np.abs(mix).max())
    if peak > 0.89:
        mix *= 0.89 / peak
    C.EDIT.mkdir(parents=True, exist_ok=True)
    out = C.EDIT / "audio_v3.wav"
    wavfile.write(str(out), SR, (np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16))
    print(f"音轨 → {out}（{total_len:.2f}s，拟音 {len(cues)} 个，峰值 {peak:.2f}）")
    return out


def main() -> None:
    import make_science_cut

    trim_map, plans, _caps, total_len = make_science_cut.build_all()
    cues = collect_cues(plans, trim_map)
    print(f"拟音落点 {len(cues)} 个：")
    for t, name, gain, key, _c in cues:
        print(f"  {t:7.2f}  {name:8s} ×{gain:.2f}  [{key}]")
    build_audio(plans, trim_map, total_len)


if __name__ == "__main__":
    main()
