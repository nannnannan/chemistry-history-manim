# -*- coding: utf-8 -*-
"""contact_sheet.py — 把渲染出的 mp4 均匀抽帧拼成联系表 PNG，用于人工核对构图 / 安全区 / 文字重叠。

用法：
    .venv\\Scripts\\python.exe tools\\contact_sheet.py <video.mp4> <out.png> [cols] [rows] [width]
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from ffmpeg_path import FFMPEG  # 跨平台解析（CHEM_FFMPEG → .venv → PATH）


def probe_duration(video: Path) -> float:
    proc = subprocess.run(
        [str(FFMPEG), "-hide_banner", "-i", str(video)],
        capture_output=True,
        text=True,
        errors="ignore",
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not match:
        raise SystemExit(f"无法解析视频时长：{video}")
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    video = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve()
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    rows = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    width = int(sys.argv[5]) if len(sys.argv) > 5 else 480

    duration = probe_duration(video)
    frames = cols * rows
    step = max(duration / frames, 0.05)
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = f"fps=1/{step:.5f},scale={width}:-1,tile={cols}x{rows}:padding=4:margin=4"
    cmd = [
        str(FFMPEG),
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(video),
        "-vf",
        vf,
        "-frames:v",
        "1",
        str(out),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg 失败：{proc.stderr}")
    print(f"duration={duration:.2f}s  frames={frames}  step={step:.2f}s  ->  {out}")


if __name__ == "__main__":
    main()
