# -*- coding: utf-8 -*-
"""prep_finale_audio.py — 从 cici_c.mp3 切出终章配乐并建立节拍网格。

用法：python tools/prep_finale_audio.py
产物：$CHEM_BUILD_DIR/audio/finale_cut.mp3 与 finale_grid.json（节拍相对片段起点）。
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ffmpeg_path import FFMPEG  # noqa: E402
import v3_config as C  # noqa: E402


def main() -> None:
    C.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    src = C.ROOT / C.FINALE["song"]
    cut = C.AUDIO_DIR / C.FINALE["cut_name"]
    grid = C.AUDIO_DIR / C.FINALE["grid_name"]
    d = float(C.FINALE["duration"])
    subprocess.run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-ss",
            f"{C.FINALE['start']:.4f}",
            "-t",
            f"{d:.4f}",
            "-i",
            str(src),
            "-af",
            f"afade=t=in:d=0.03,afade=t=out:st={d - 1.6:.2f}:d=1.6",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "256k",
            str(cut),
        ],
        check=True,
    )
    print(f"终章配乐 → {cut}")
    import beat_grid

    argv = sys.argv
    sys.argv = ["beat_grid.py", str(cut), str(grid), str(C.FINALE["bpm"])]
    try:
        beat_grid.main()
    finally:
        sys.argv = argv
    print(f"终章节拍网格 → {grid}")


if __name__ == "__main__":
    main()
