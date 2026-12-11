# -*- coding: utf-8 -*-
"""trim_static.py — 检测并压缩分幕片段中的"静帧凝视段"（wait 期间画面完全静止）。

静帧段在 2D 幕里是纯静止画面（无 updater / 无相机运动），剪掉不会产生跳变；
检测方式：低分辨率灰度帧差分，连续 ≥min_run 秒低于阈值即视为静帧段。

V3：片段清单与路径来自 v3_config；fixed 片段（冷开场 / 终章）不裁剪，原样复制。

用法：
    python tools/trim_static.py --measure        # 只统计，不产出文件
    python tools/trim_static.py                 # 产出 $CHEM_BUILD_DIR/edit/trimmed/*.mp4 与 trim_map.json
    python tools/trim_static.py --skip-existing [--redo act1,act3] [--show-runs]
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ffmpeg_path import FFMPEG  # noqa: E402
import v3_config as C  # noqa: E402

FPS = 15
KEEP = 0.40  # 每个静帧段保留的秒数
MIN_RUN = 1.20  # 至少这么长的静帧段才压缩
PIX_THR = 15  # 单像素灰度变化超过此值才算"变了"（0-255）
MIN_PIX = 6  # 一帧里变化像素少于这个数即视为静止
LAG = 7  # 比较间隔（帧，按 FPS=15 即约 0.47 s）


def probe_duration(path: Path) -> float:
    proc = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True, errors="ignore"
    )
    import re

    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not m:
        raise SystemExit(f"无法解析时长：{path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def gray_frames(path: Path, w: int = 480, h: int = 270) -> np.ndarray:
    cmd = [
        FFMPEG,
        "-v",
        "error",
        "-i",
        str(path),
        "-vf",
        f"fps={FPS},scale={w}:{h},format=gray",
        "-f",
        "rawvideo",
        "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w).astype(np.float32)


def find_static_runs(frames: np.ndarray):
    # 判据：相隔 LAG 帧（约 0.47 s）的两帧之间"明显变化"的像素数。
    # 不用相邻帧、也不用全画面平均差：相邻帧会漏掉慢速淡入淡出，
    # 平均差会把小发光体（电子、光子）的运动淹没。
    diff = np.abs(frames[LAG:] - frames[:-LAG])
    changed = (diff > PIX_THR).sum(axis=(1, 2))
    static = changed < MIN_PIX
    runs = []
    start = None
    for i, flag in enumerate(static):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            if (i - start) / FPS >= MIN_RUN:
                runs.append((start / FPS, i / FPS))
            start = None
    if start is not None and (len(static) - start) / FPS >= MIN_RUN:
        runs.append((start / FPS, len(static) / FPS))
    return runs


def main() -> None:
    measure = "--measure" in sys.argv
    skip_existing = "--skip-existing" in sys.argv
    redo = set()
    for i, arg in enumerate(sys.argv):
        if arg == "--redo" and i + 1 < len(sys.argv):
            redo = set(sys.argv[i + 1].split(","))
    out_dir = C.TRIM_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    old_map = {}
    if skip_existing and C.TRIM_MAP.exists():
        old_map = json.loads(C.TRIM_MAP.read_text(encoding="utf-8"))
    mapping = {}
    total_before = total_after = 0.0
    for key, spec in C.CLIPS.items():
        rel = C.clip_rel(spec["module"], spec["scene"])
        src = C.MEDIA / rel
        if not src.exists():
            print(f"{key:6} 缺少源片段，跳过：{rel}")
            continue
        fixed = bool(spec.get("fixed"))
        keep = C.KEEP_OVERRIDE.get(key, KEEP)
        if (
            skip_existing
            and key in old_map
            and key not in redo
            and (out_dir / f"{key}_trim.mp4").exists()
        ):
            mapping[key] = old_map[key]
            continue
        duration = probe_duration(src)
        if fixed:
            runs = []
            keep_segments = [[0.0, round(duration, 3)]]
        else:
            frames = gray_frames(src)
            runs = find_static_runs(frames)
            keep_segments = []
            cursor = 0.0
            for a, b in runs:
                # 保留段不得超过静帧段终点（否则与下一段重叠、成片会重复播放一小段）
                kept_end = min(a + keep, b)
                if a - cursor > 0.02:
                    keep_segments.append([cursor, kept_end])
                else:
                    if keep_segments:
                        keep_segments[-1][1] = kept_end
                    else:
                        keep_segments.append([0.0, kept_end])
                cursor = b
            if duration - cursor > 0.02:
                keep_segments.append([cursor, duration])
        after = sum(b - a for a, b in keep_segments)
        total_before += duration
        total_after += after
        mapping[key] = {
            "source": rel,
            "fixed": fixed,
            "duration": round(duration, 3),
            "trimmed_duration": round(after, 3),
            "static_runs": [[round(a, 3), round(b, 3)] for a, b in runs],
            "keep_segments": [[round(a, 3), round(b, 3)] for a, b in keep_segments],
        }
        tag = "固定（原速）" if fixed else f"静帧段 {len(runs):2d} 个，共 {sum(b - a for a, b in runs):5.2f}s"
        print(f"{key:6} {duration:6.2f}s → {after:6.2f}s  {tag}")
        if "--show-runs" in sys.argv and runs:
            print("        " + ", ".join(f"[{a:.2f}-{b:.2f}]" for a, b in runs))
        if not measure:
            out = out_dir / f"{key}_trim.mp4"
            if fixed:
                shutil.copyfile(src, out)
            else:
                parts = []
                for i, (a, b) in enumerate(keep_segments):
                    parts.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[s{i}]")
                labels = "".join(f"[s{i}]" for i in range(len(keep_segments)))
                flt = ";".join(parts) + f";{labels}concat=n={len(keep_segments)}:v=1:a=0,fps=60[v]"
                subprocess.run(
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
                        "14",
                        "-pix_fmt",
                        "yuv420p",
                        str(out),
                    ],
                    check=True,
                )
    print(f"\n合计 {total_before:.2f}s → {total_after:.2f}s（压缩 {100 * (1 - total_after / max(total_before, 1e-9)):.1f}%）")
    if not measure:
        C.TRIM_MAP.write_text(json.dumps(mapping, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"映射 → {C.TRIM_MAP}")


if __name__ == "__main__":
    main()
