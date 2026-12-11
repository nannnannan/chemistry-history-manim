# -*- coding: utf-8 -*-
"""sync_check.py — 音画同步客观验证（双歌曲分段版）。

从成片抽出音轨，计算谱通量起音包络，检查：
  1. 各幕切点（小节线）处的起音强度是否显著高于全曲 75 分位；
  2. 各幕高光拍点处的起音强度。

用法：
    .venv\\Scripts\\python.exe tools\sync_check.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
from ffmpeg_path import FFMPEG  # 跨平台解析（CHEM_FFMPEG → .venv → PATH）
sys.path.insert(0, str(ROOT / "tools"))
import v3_config as C  # noqa: E402
from make_science_cut import build_plan, resolve_part_media  # noqa: E402

FILM = C.OUT
PARTS = C.PARTS
TRIM_MAP = C.TRIM_MAP


def load_audio(path: Path, sr: int = 22050) -> np.ndarray:
    cmd = [str(FFMPEG), "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def main() -> None:
    trim_map = json.loads(TRIM_MAP.read_text(encoding="utf-8"))
    sr = 22050
    y = load_audio(FILM, sr)
    _, t, Z = signal.stft(y, fs=sr, nperseg=2048, noverlap=2048 - 512, boundary=None, padded=False)
    logmag = np.log1p(100.0 * np.abs(Z))
    flux = np.maximum(0.0, np.diff(logmag, axis=1)).sum(axis=0)
    flux = np.concatenate([[0.0], flux])
    flux = np.maximum(flux - signal.medfilt(flux, 31), 0.0)

    def strength(x: float, half: float = 0.06) -> float:
        mask = (t >= x - half) & (t <= x + half)
        return float(flux[mask].max()) if mask.any() else 0.0

    p75 = float(np.percentile(flux, 75))
    print(f"全曲起音强度 75 分位 = {p75:.1f}")

    offset = 0.0
    for part in PARTS:
        if not part["acts"]:
            continue
        grid = json.loads(resolve_part_media(part)[1].read_text(encoding="utf-8"))
        plan = build_plan(part, grid, trim_map)
        print(f"\n[{part['name']}] 片内起点 {offset:.2f} s")
        print("  幕切点：")
        base = offset - float(plan[0]["start"])  # 配乐时间 → 片内时间
        for p in plan[1:]:
            s = strength(p["start"] + base)
            print(f"    {p['key']:8} {p['start'] + base:7.2f}s  强度 {s:7.1f}  {'✓' if s > p75 else '偏弱'}")
        print("  高光拍点：")
        for p in plan:
            s = strength(p["hl_at"] + base)
            print(f"    {p['key']:8} {p['hl_at'] + base:7.2f}s  强度 {s:7.1f}  {'✓' if s > p75 else '偏弱'}  {p['hl_name']}")
        offset += plan[-1]["end"] - plan[0]["start"]


if __name__ == "__main__":
    main()
