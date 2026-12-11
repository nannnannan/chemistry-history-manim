# -*- coding: utf-8 -*-
"""ffmpeg_path.py — 跨平台解析 ffmpeg 可执行文件。

优先级：环境变量 CHEM_FFMPEG → 仓库 .venv（Windows: Scripts/ffmpeg.exe；Linux/macOS: bin/ffmpeg）→ PATH。
所有 V3 工具统一从这里取 FFMPEG，不再硬编码 Windows 路径。
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def resolve_ffmpeg() -> str:
    env = os.environ.get("CHEM_FFMPEG")
    if env:
        if Path(env).exists():
            return env
        found_env = shutil.which(env)
        if found_env:
            return found_env
    for cand in (
        ROOT / ".venv" / "Scripts" / "ffmpeg.exe",
        ROOT / ".venv" / "bin" / "ffmpeg",
    ):
        if cand.exists():
            return str(cand)
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise SystemExit(
        "找不到 ffmpeg：请设置环境变量 CHEM_FFMPEG，或把 ffmpeg 放进 .venv 或 PATH"
    )


FFMPEG = resolve_ffmpeg()
