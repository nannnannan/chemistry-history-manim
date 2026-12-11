# -*- coding: utf-8 -*-
"""v3_verify.py — V3 成片验收：帧卫生扫描 + 音画同步校验。

  1. 异常黑帧：全片低分辨率灰度扫描，报告 ≥0.4s 的近黑段（只应出现在片头淡入与片尾淡出）。
  2. 转场接缝：每个幕切点前后各取一帧，确认是光爆色（无黑场断气）。
  3. 安全区：左右各 16px、上方 12px 的边缘条带不应有亮像素（底栏按设计贴下缘，单独统计）。
  4. 音画同步：幕切点与高光拍点处的起音强度 vs 全曲 75 分位。
  5. 拟音落点：每个 SFX 在成片音轨的对应频段上是否有能量抬升。
  6. 输出联系表与高光抽帧到 $CHEM_BUILD_DIR/check/。

用法：python tools/v3_verify.py [--sample]
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ffmpeg_path import FFMPEG  # noqa: E402
import v3_config as C  # noqa: E402
import make_science_cut as M  # noqa: E402


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, check=True)


def gray_frames(path: Path, fps: float = 10.0, w: int = 160, h: int = 90) -> np.ndarray:
    raw = run(
        [
            FFMPEG,
            "-v",
            "error",
            "-i",
            str(path),
            "-vf",
            f"fps={fps},scale={w}:{h},format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    ).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w)


def grab_luma(path: Path, t: float) -> float:
    raw = run(
        [
            FFMPEG,
            "-v",
            "error",
            "-ss",
            f"{max(t, 0.0):.3f}",
            "-i",
            str(path),
            "-frames:v",
            "1",
            "-vf",
            "scale=160:90,format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    ).stdout
    return float(np.frombuffer(raw, dtype=np.uint8).mean()) if raw else -1.0


def strip_max(path: Path, crop: str, step: float = 3.0) -> np.ndarray:
    """按 step 秒抽帧，取某个边缘条带（crop=w:h:x:y）的最大亮度序列。"""
    raw = run(
        [
            FFMPEG,
            "-v",
            "error",
            "-i",
            str(path),
            "-vf",
            f"fps=1/{step},crop={crop},format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    ).stdout
    arr = np.frombuffer(raw, dtype=np.uint8)
    w, h = (int(x) for x in crop.split(":")[:2])
    if not arr.size:
        return np.zeros(0), np.zeros(0)
    frames = arr.reshape(-1, h, w)
    return frames.max(axis=(1, 2)), frames.reshape(len(frames), -1).mean(axis=1)


def load_audio(path: Path, sr: int = 22050) -> np.ndarray:
    raw = run(
        [FFMPEG, "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    ).stdout
    return np.frombuffer(raw, dtype=np.float32)


def main() -> None:
    sample = "--sample" in sys.argv
    film = C.FINAL_DIR / "sample_v3_1080p60.mp4" if sample else C.OUT
    if not film.exists():
        raise SystemExit(f"成片不存在：{film}")
    check = C.BUILD / "check"
    check.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []

    def say(msg: str = "") -> None:
        print(msg)
        lines.append(msg)

    trim_map, plans, _caps, total_len = M.build_all(C.SAMPLE_PARTS if sample else None)
    duration = M.probe_duration(film)
    say(f"== 成片 {film.name}  时长 {duration:.2f}s（计划 {total_len:.2f}s） ==")

    # 1) 异常黑帧
    frames = gray_frames(film, fps=10.0, w=320, h=180)
    # 判据用「整帧最大亮度」：只有全帧没有任何亮像素才算黑帧
    #（冷开场的快闪图形很小，平均亮度低但不是黑场）
    maxs = frames.reshape(len(frames), -1).max(axis=1)
    black = maxs < 28
    runs, start = [], None
    for i, flag in enumerate(black):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            if (i - start) / 10.0 >= 0.4:
                runs.append((start / 10.0, i / 10.0))
            start = None
    if start is not None and (len(black) - start) / 10.0 >= 0.4:
        runs.append((start / 10.0, len(black) / 10.0))
    say(f"\n[1] 近黑段（≥0.4s）：{len(runs)} 段")
    for a, b in runs:
        tag = "（片头 / 片尾，预期）" if (a < 1.0 or b > total_len - 2.0) else "  ← 需检查"
        say(f"    {a:7.2f}–{b:7.2f}s  {tag}")

    # 2) 转场接缝 + 4) 同步
    sr = 22050
    y = load_audio(film, sr)
    _, t, Z = signal.stft(y, fs=sr, nperseg=2048, noverlap=2048 - 512, boundary=None, padded=False)
    logmag = np.log1p(100.0 * np.abs(Z))
    flux = np.maximum(0.0, np.diff(logmag, axis=1)).sum(axis=0)
    flux = np.concatenate([[0.0], flux])
    flux = np.maximum(flux - signal.medfilt(flux, 31), 0.0)
    p75 = float(np.percentile(flux, 75))

    def strength(x: float, half: float = 0.06) -> float:
        mask = (t >= x - half) & (t <= x + half)
        return float(flux[mask].max()) if mask.any() else 0.0

    say("\n[2] 转场接缝（切点前后一帧的平均亮度，光爆应 > 90）")
    offset = 0.0
    cut_points = []
    for part, plan in plans:
        base = offset - float(plan[0]["start"])  # 配乐时间 → 片内时间
        for p in plan[1:]:
            cut_points.append((p["key"], p["start"] + base))
        offset += plan[-1]["end"] - plan[0]["start"]
    for key, tc in cut_points:
        before, after = grab_luma(film, tc - 0.03), grab_luma(film, tc + 0.03)
        ok = "✓" if (before > 90 and after > 90) else "✗"
        say(f"    {key:8} {tc:7.2f}s  前 {before:6.1f}  后 {after:6.1f}  {ok}")

    # 3) 安全区
    say("\n[3] 安全区（边缘条带最大亮度，> 60 视为越界）")
    for name, crop in (("左 16px", "16:1080:0:0"), ("右 16px", "16:1080:1904:0"), ("上 12px", "1920:12:0:0")):
        mx, mean = strip_max(film, crop)
        flash = mean > 120  # 满屏光爆帧：整条边缘都是亮的，属转场设计
        flagged = np.flatnonzero((mx > 60) & ~flash)
        bad = int(flagged.size)
        where = "  越界时刻：" + ", ".join(f"{int(i * 3)}s" for i in flagged) if bad else ""
        say(f"    {name}: 抽检 {len(mx)} 帧，越界 {bad} 帧（另有 {int(flash.sum())} 帧为满屏光爆，按设计豁免）{where}")
    mx, _mean = strip_max(film, "1920:20:0:1060")
    say(f"    下 20px（底栏，按设计存在）：抽检 {len(mx)} 帧，有内容 {int((mx > 60).sum())} 帧")

    say(f"\n[4] 音画同步（全曲起音强度 75 分位 = {p75:.1f}）")
    offset = 0.0
    for part, plan in plans:
        base = offset - float(plan[0]["start"])
        say(f"  [{part['name']}]")
        for p in plan:
            s_cut = strength(p["start"] + base) if p["start"] > 0 else 0.0
            s_hl = strength(p["hl_at"] + base)
            say(
                f"    {p['key']:8} 切点 {p['start'] + base:7.2f}s 强度 {s_cut:7.1f} "
                f"{'✓' if s_cut > p75 or p['start'] == 0 else '偏弱'}   "
                f"高光 {p['hl_at'] + base:7.2f}s 强度 {s_hl:7.1f} {'✓' if s_hl > p75 else '偏弱'}",
            )
        offset += plan[-1]["end"] - plan[0]["start"]

    # 5) 拟音落点
    try:
        import sfx_mixer

        cues = sfx_mixer.collect_cues(plans, trim_map)
    except Exception as exc:
        cues = []
        say(f"\n[5] 拟音落点不可用：{exc}")
    if cues:
        bands = {
            "sub": (30, 120),
            "boom": (30, 200),
            "whoosh": (300, 3000),
            "riser": (300, 6000),
            "stamp": (100, 2500),
            "tick": (1500, 9000),
            "blip": (1000, 6000),
            "roll": (1500, 9000),
            "chime": (1200, 9000),
            "ping": (2000, 9000),
            "crack": (2500, 9500),
            "shimmer": (3000, 9000),
        }
        say(f"\n[5] 拟音落点 {len(cues)} 个（成片音轨对应频段的能量抬升）")
        hits = 0
        for tc, name, _gain, key, _c in cues:
            lo, hi = bands.get(name, (2000, 9000))
            sos = signal.butter(2, [lo, hi], "band", fs=sr, output="sos")
            i0, i1 = int(max(tc - 0.30, 0) * sr), int(tc * sr)
            i2 = int(min(tc + 0.20, len(y) / sr) * sr)
            if i1 <= i0 or i2 <= i1:
                continue
            seg_pre = signal.sosfilt(sos, y[i0:i1])
            seg_post = signal.sosfilt(sos, y[i1:i2])
            ratio = float(np.sqrt(np.mean(seg_post ** 2)) / max(np.sqrt(np.mean(seg_pre ** 2)), 1e-6))
            ok = ratio > 1.15
            hits += ok
            if not ok:
                say(f"    {tc:7.2f}s {name:8s} [{key}] 抬升 ×{ratio:.2f}（被 BGM 掩盖或过轻）")
        say(f"    可检出 {hits}/{len(cues)}")

    # 6) 联系表
    sheet = check / ("sample_sheet.png" if sample else "v3_sheet.png")
    run(
        [
            FFMPEG,
            "-y",
            "-v",
            "error",
            "-i",
            str(film),
            "-vf",
            "fps=1/4,scale=320:-1,tile=8x8",
            "-frames:v",
            "1",
            str(sheet),
        ]
    )
    say(f"\n[6] 联系表 → {sheet}")
    (check / ("sample_report.txt" if sample else "v3_report.txt")).write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
