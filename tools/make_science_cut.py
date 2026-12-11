# -*- coding: utf-8 -*-
"""make_science_cut.py — 《化学之美》V3 成片剪辑（上篇 / 下篇 / 终章 三段式）。

流程
  1. 读入 trim_map.json（原片时间 → 精简片段时间，静态凝视段已被压缩）
  2. 每一段（Part）有自己的配乐与节拍网格：幕边界必须落在该曲的拍点上（脚本强制校验）
  3. 每一幕切成两段分别提速，使"高光时刻"精确落在拍点；
     fixed 片段（冷开场 / 终章）按原速放入，不裁剪不提速
  4. 字幕：原片时间 → 精简时间 → 配乐时间（两级映射），保证最小可读时长
  5. 逐段提速 → 拼接 → 烧字幕（V3 电影字幕：底部居中 / 无底框 / 柔和阴影 / 衬线体）
     → 混入 sfx_mixer 生成的音轨（BGM 过门 + 拟音 + 闪避 + 响度规范化）

用法：
    python tools/make_science_cut.py --dry-run     # 只打印卡点方案、字幕表与拟音落点
    python tools/make_science_cut.py               # 生成成片
    python tools/make_science_cut.py --final-only [--redo act1,act3]
    python tools/make_science_cut.py --no-audio    # 只出画面（调试用）
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan_utils import auto_boundaries  # noqa: E402
from ffmpeg_path import FFMPEG  # noqa: E402
import v3_config as C  # noqa: E402

MIN_CAP = C.MIN_CAP
GAP = C.GAP


def ass_time(t: float) -> str:
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def run(cmd: list[str], cwd: Path | None = None) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="ignore", cwd=cwd)
    if proc.returncode != 0:
        raise SystemExit("ffmpeg 失败：\n" + proc.stderr[-3000:])


def probe_duration(path: Path) -> float:
    proc = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True, errors="ignore"
    )
    import re

    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not m:
        raise SystemExit(f"无法解析时长：{path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def loudnorm_filter(path: Path, target: str = "I=-14:TP=-1.5:LRA=11") -> str:
    """两遍 loudnorm：先测量，再线性增益到目标响度（不做动态抽吸）。"""
    import re

    proc = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(path), "-af", f"loudnorm={target}:print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
        errors="ignore",
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr, re.DOTALL)
    if not m:
        return f"loudnorm={target}"
    data = json.loads(m.group(0))
    return (
        f"loudnorm={target}:measured_I={data['input_i']}:measured_TP={data['input_tp']}"
        f":measured_LRA={data['input_lra']}:measured_thresh={data['input_thresh']}"
        f":offset={data['target_offset']}:linear=true"
    )


def resolve_part_media(part: dict) -> tuple[Path, Path]:
    """返回 (配乐路径, 节拍网格路径)。终章的配乐由 prep_finale_audio.py 生成。"""
    if part.get("song") is None:
        return (
            C.AUDIO_DIR / C.FINALE["cut_name"],
            C.AUDIO_DIR / C.FINALE["grid_name"],
        )
    return C.ROOT / part["song"], C.ROOT / part["grid"]


def map_trim(segments, t: float) -> float:
    """原片时间 → 精简片段时间（静态段被压缩后的时间轴）。"""
    out = 0.0
    for a, b in segments:
        if t <= a:
            return out
        if t <= b:
            return out + (t - a)
        out += b - a
    return out


def build_plan(part: dict, grid: dict, trim_map: dict) -> list[dict]:
    beats = grid["beats"]
    downbeats = set(round(b, 2) for b in grid["downbeats"])
    song_path, _ = resolve_part_media(part)
    song_offset = float(part.get("song_offset", 0.0))

    if part.get("auto"):
        # 固定片段（冷开场）之后的各幕由动态规划排到小节线上，使提速倍率尽量一致
        song_len = float(part.get("song_len", probe_duration(song_path)))
        auto_acts = [a for a in part["acts"] if not a.get("fixed")]
        fixed_end = max([float(a["end"]) for a in part["acts"] if a.get("fixed")] + [song_offset])
        durs = [float(trim_map[a["key"]]["trimmed_duration"]) for a in auto_acts]
        bounds = auto_boundaries(durs, grid["downbeats"], song_len, fixed_end)
        for act, b0, b1 in zip(auto_acts, bounds[:-1], bounds[1:]):
            act["start"], act["end"] = round(b0, 2), round(b1, 2)
        print(
            "[%s] 自动排幕边界：%s"
            % (part["name"], ", ".join("%.2f" % b for b in bounds)),
        )

    off_grid = []
    for act in part["acts"][:-1]:
        for label, x in (("start", act["start"]), ("end", act["end"])):
            if x == 0.0:
                continue
            nearest = min(beats, key=lambda b: abs(b - x))
            if abs(nearest - x) > 0.02:
                off_grid.append(
                    f"{act['key']}.{label}={x} 偏离最近拍点 {nearest:.2f} 达 {x - nearest:+.2f}s"
                )
    if off_grid:
        raise SystemExit(
            f"[{part['name']}] 幕边界不在节拍网格上：\n  " + "\n  ".join(off_grid)
        )

    plan = []
    for act in part["acts"]:
        tm = trim_map[act["key"]]
        dur = float(tm["trimmed_duration"])
        span = act["end"] - act["start"]
        if act.get("fixed"):
            if abs(dur - span) > 0.08:
                raise SystemExit(
                    f"[{part['name']}] {act['key']} 为固定片段：实际 {dur:.2f}s ≠ 配乐区间 {span:.2f}s"
                )
            plan.append(
                dict(
                    act,
                    dur=dur,
                    hl=dur,
                    span=span,
                    f_avg=1.0,
                    hl_at=act["end"],
                    f1=1.0,
                    f2=1.0,
                    fixed=True,
                    on_downbeat=True,
                    hl_on_downbeat=False,
                    hl_name=act.get("hl_name", "原速"),
                )
            )
            continue
        hl = map_trim(tm["keep_segments"], act["hl_orig"])
        f_avg = dur / span
        target = act["start"] + hl / f_avg
        hl_at = min(beats, key=lambda b: abs(b - target))
        # 高光优先落在强拍：若最近的强拍使前后速度差 ≤10%，就取强拍
        down = min(grid["downbeats"], key=lambda b: abs(b - target))
        if down != hl_at and act["start"] < down < act["end"]:
            f1d = hl / (down - act["start"])
            f2d = (dur - hl) / (act["end"] - down)
            if max(f1d, f2d) / min(f1d, f2d) <= 1.10:
                hl_at = down
        f1 = hl / (hl_at - act["start"])
        f2 = (dur - hl) / (act["end"] - hl_at)
        plan.append(
            dict(
                act,
                dur=dur,
                hl=hl,
                span=span,
                f_avg=f_avg,
                hl_at=hl_at,
                f1=f1,
                f2=f2,
                fixed=False,
                on_downbeat=round(act["start"], 2) in downbeats or act["start"] == 0.0,
                hl_on_downbeat=round(hl_at, 2) in downbeats,
            )
        )
    return plan


def map_time(p: dict, tt: float) -> float:
    """精简片段时间 → 配乐时间轴（固定片段为恒等映射）。"""
    if p.get("fixed"):
        return p["start"] + tt
    if tt <= p["hl"]:
        return p["start"] + tt / p["f1"]
    return p["hl_at"] + (tt - p["hl"]) / p["f2"]


def build_captions(plan: list[dict], captions: list, trim_map: dict, offset: float) -> list[list]:
    by_key = {p["key"]: p for p in plan}
    # 配乐时间 → 片内时间：减去本段配乐的起点（如 part2 从 2.66s 的强拍起用），再加上本段在片内的偏移
    base = offset - float(plan[0]["start"])
    caps = []
    for key, cs, ce, text in captions:
        p = by_key[key]
        segs = trim_map[key]["keep_segments"]
        a = map_time(p, map_trim(segs, cs))
        b = map_time(p, map_trim(segs, ce))
        caps.append([a + base, b + base, text, key])
    caps.sort(key=lambda c: c[0])
    for i, cap in enumerate(caps):
        if cap[1] - cap[0] < MIN_CAP:
            cap[1] = cap[0] + MIN_CAP
        if i + 1 < len(caps):
            nxt = caps[i + 1]
            if nxt[0] < cap[1] + GAP:
                shift = cap[1] + GAP - nxt[0]
                nxt[0] += shift
                nxt[1] += shift
    return caps


def write_ass(all_caps: list[list], path: Path) -> None:
    """V3 字幕：底部居中、无底框、柔和文字阴影、Noto Serif SC 衬线体。"""
    s = C.ASS_CAPTION_STYLE
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{s["font"]},{s["size"]},{s["primary"]},&H000000FF,{s["outline_colour"]},{s["back_colour"]},0,0,0,0,100,100,2,0,1,{s["outline"]},{s["shadow"]},2,120,120,{s["margin_v"]},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [
        f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Caption,,0,0,0,,{{\\blur{s['blur']}\\fad(220,220)}}{text}"
        for a, b, text, _ in all_caps
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8-sig")


def build_all(parts: list | None = None) -> tuple[dict, list, list, float]:
    """返回 (trim_map, plans, all_caps, total_len)。plans = [(part, plan)]，字幕已带片内偏移。"""
    if not C.TRIM_MAP.exists():
        raise SystemExit(f"缺少 {C.TRIM_MAP}：请先运行 tools/trim_static.py")
    trim_map = json.loads(C.TRIM_MAP.read_text(encoding="utf-8"))
    parts = parts if parts is not None else C.PARTS
    offset = 0.0
    plans = []
    all_caps = []
    for part in parts:
        if not part["acts"]:
            continue
        _, grid_path = resolve_part_media(part)
        if not grid_path.exists():
            raise SystemExit(f"缺少节拍网格 {grid_path}（终章请先运行 tools/prep_finale_audio.py）")
        grid = json.loads(grid_path.read_text(encoding="utf-8"))
        plan = build_plan(part, grid, trim_map)
        plans.append((part, plan))
        span = plan[-1]["end"] - plan[0]["start"]
        caps = build_captions(plan, part["captions"], trim_map, offset)
        all_caps.extend(caps)
        offset += span
    return trim_map, plans, all_caps, offset


def print_plan(plans: list, total_len: float) -> None:
    offset = 0.0
    for part, plan in plans:
        _, grid_path = resolve_part_media(part)
        grid = json.loads(grid_path.read_text(encoding="utf-8"))
        total = sum(p["dur"] for p in plan)
        span = plan[-1]["end"] - plan[0]["start"]
        print(
            f"\n[{part['name']}] {part.get('title', '')}  {grid['bpm']:.3f} BPM，"
            f"拍长 {grid['beat_period']:.4f} s，小节 {grid['bar']:.4f} s",
        )
        print(
            f"{'幕':8} {'精简后':>7} {'配乐区间':>16} {'高光@拍点':>9} {'f1':>6} {'f2':>6} {'f平均':>6}  切点/高光  高光"
        )
        for p in plan:
            print(
                f"{p['key']:8} {p['dur']:7.2f} {p['start']:7.2f}→{p['end']:7.2f} {p['hl_at']:9.2f} "
                f"{p['f1']:6.3f} {p['f2']:6.3f} {p['f_avg']:6.3f}  "
                f"{'强拍' if p['on_downbeat'] else '拍点'}/{'强拍' if p['hl_on_downbeat'] else '拍点'}  {p['hl_name']}"
            )
        print(
            f"精简后 {total:.2f} s → 本段 {span:.2f} s（平均提速 {total / span:.3f}×），"
            f"片内 {offset:.2f}–{offset + span:.2f} s",
        )
        offset += span
    print(f"\n全片 {total_len:.2f} s")


def main() -> None:
    dry = "--dry-run" in sys.argv
    final_only = "--final-only" in sys.argv
    no_audio = "--no-audio" in sys.argv
    sample = "--sample" in sys.argv  # 最小可验证样片：冷开场 + act5
    out_path = C.FINAL_DIR / "sample_v3_1080p60.mp4" if sample else C.OUT
    redo = set()
    for i, arg in enumerate(sys.argv):
        if arg == "--redo" and i + 1 < len(sys.argv):
            redo = set(sys.argv[i + 1].split(","))

    trim_map, plans, all_caps, total_len = build_all(C.SAMPLE_PARTS if sample else None)
    for cap in all_caps:  # 字幕不得超出片尾
        cap[1] = min(cap[1], total_len - 0.15)
    C.EDIT.mkdir(parents=True, exist_ok=True)
    print_plan(plans, total_len)

    ass_path = C.EDIT / "captions_v3.ass"
    write_ass(all_caps, ass_path)
    print(f"\n字幕 {len(all_caps)} 条 → {ass_path.name}")
    for a, b, text, key in all_caps:
        print(f"  {a:7.2f}–{b:7.2f} ({b - a:4.1f}s) [{key}] {text}")

    if dry:
        try:
            import sfx_mixer

            cues = sfx_mixer.collect_cues(plans, trim_map)
            print(f"\n拟音落点 {len(cues)} 个：")
            for t, name, gain, key, _meta in cues:
                print(f"  {t:7.2f}  {name:8s} ×{gain:.2f}  [{key}]")
        except Exception as exc:  # 拟音表只是辅助信息
            print(f"\n（拟音落点表不可用：{exc}）")
        return

    # 1) 逐幕提速（固定片段原速复制）
    part_files = []
    for part, plan in plans:
        clips = []
        for p in plan:
            src = C.TRIM_DIR / f"{p['key']}_trim.mp4"
            out = C.EDIT / f"{p['key']}_v3.mp4"
            if final_only and out.exists() and p["key"] not in redo:
                clips.append(out)
                continue
            if p.get("fixed"):
                shutil.copyfile(src, out)
            else:
                flt = (
                    f"[0:v]trim=start=0:end={p['hl']:.4f},setpts=(PTS-STARTPTS)/{p['f1']:.6f}[a];"
                    f"[0:v]trim=start={p['hl']:.4f}:end={p['dur']:.4f},setpts=(PTS-STARTPTS)/{p['f2']:.6f}[b];"
                    f"[a][b]concat=n=2:v=1:a=0,fps=60[v]"
                )
                run(
                    [
                        FFMPEG,
                        "-y",
                        "-hide_banner",
                        "-loglevel",
                        "error",
                        "-i",
                        str(src),
                        "-filter_complex",
                        flt,
                        "-map",
                        "[v]",
                        "-an",
                        "-c:v",
                        "libx264",
                        "-preset",
                        "medium",
                        "-crf",
                        "15",
                        "-pix_fmt",
                        "yuv420p",
                        str(out),
                    ]
                )
            clips.append(out)
            print(f"  片段就绪 {p['key']}")
        list_file = C.EDIT / f"concat_{part['name']}.txt"
        list_file.write_text(
            "\n".join("file '" + str(c).replace("\\", "/") + "'" for c in clips) + "\n",
            encoding="utf-8",
        )
        part_file = C.EDIT / f"{part['name']}_video.mp4"
        run(
            [
                FFMPEG,
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_file),
                "-c",
                "copy",
                str(part_file),
            ]
        )
        part_files.append(part_file)

    # 2) 全部拼接
    list_file = C.EDIT / "concat_parts.txt"
    list_file.write_text(
        "\n".join("file '" + str(c).replace("\\", "/") + "'" for c in part_files) + "\n",
        encoding="utf-8",
    )
    video = C.EDIT / "video_v3.mp4"
    run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_file),
            "-c",
            "copy",
            str(video),
        ]
    )

    # 3) 音轨：BGM 过门 + 拟音 + 闪避（sfx_mixer）
    audio = None
    if not no_audio:
        import sfx_mixer

        audio = sfx_mixer.build_audio(plans, trim_map, total_len)

    # 4) 烧字幕 + 混音 + 响度规范化
    C.FINAL_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(video)]
    if audio is not None:
        cmd += ["-i", str(audio)]
        flt = "[0:v]ass=captions_v3.ass[v];" + f"[1:a]{loudnorm_filter(audio)}[a]"
        cmd += [
            "-filter_complex",
            flt,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
        ]
    else:
        cmd += ["-filter_complex", "[0:v]ass=captions_v3.ass[v]", "-map", "[v]", "-an"]
    cmd += [
        "-t",
        f"{total_len:.2f}",
        "-r",
        "60",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out_path),
    ]
    run(cmd, cwd=C.EDIT)
    print(f"成片 → {out_path}")


if __name__ == "__main__":
    main()
