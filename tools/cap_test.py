# -*- coding: utf-8 -*-
"""cap_test.py — 字幕样式 / 位置像素级测量（开发期用，帧差分法）。"""
from __future__ import annotations
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
from ffmpeg_path import FFMPEG  # 跨平台解析（CHEM_FFMPEG → .venv → PATH）
OUT = ROOT / "output" / "check"
SRC = ROOT / "media" / "act5_rutherford" / "videos" / "act5_rutherford" / "1080p60" / "RutherfordScattering.mp4"

TEMPLATE = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Noto Sans SC,{fs},&H00FFFFFF,&H000000FF,&H78000000,&H78000000,0,0,0,0,100,100,1.5,0,3,{pad},0,{align},80,80,{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:02:00.00,Cap,,0,0,0,,1911年，卢瑟福用α粒子轰击金箔
"""

CASES = [
    ("top_mv126_fs44", dict(fs=44, pad=10, align=8, mv=126)),
    ("top_mv134_fs40", dict(fs=40, pad=8, align=8, mv=134)),
    ("top_mv140_fs36", dict(fs=36, pad=6, align=8, mv=140)),
    ("bottom_mv903_fs40", dict(fs=40, pad=8, align=2, mv=903)),
    ("bottom_mv880_fs44", dict(fs=44, pad=10, align=2, mv=880)),
]


def frame(path: Path, vf: str | None, out: Path) -> np.ndarray:
    cmd = [str(FFMPEG), "-y", "-hide_banner", "-loglevel", "error", "-ss", "17.2", "-i", str(path)]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-frames:v", "1", str(out)]
    subprocess.run(cmd, check=True)
    return np.asarray(Image.open(out).convert("L"), dtype=float)


ref = frame(SRC, None, OUT / "capref.png")

for name, cfg in CASES:
    ass = OUT / f"captest_{name}.ass"
    ass.write_text(TEMPLATE.format(**cfg), encoding="utf-8-sig")
    cap = frame(SRC, f"ass={ass.relative_to(ROOT).as_posix()}", OUT / f"captest_{name}.png")
    diff = np.abs(cap - ref) > 25
    rows = np.flatnonzero(diff.sum(axis=1) > 5)
    cols = np.flatnonzero(diff.sum(axis=0) > 3)
    if len(rows) == 0:
        print(f"{name:22} 未检测到字幕")
        continue
    print(f"{name:22} align={cfg['align']} marginV={cfg['mv']:4d} fs={cfg['fs']:3d} -> "
          f"box rows [{rows.min()},{rows.max()}] cols [{cols.min()},{cols.max()}]")
