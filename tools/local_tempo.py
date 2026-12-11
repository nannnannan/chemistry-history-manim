# -*- coding: utf-8 -*-
"""local_tempo.py — 分段速度分析：检查一首歌的速度是否稳定。

用法：
    .venv\\Scripts\\python.exe tools\\local_tempo.py output\\audio\\mingyue.mp3 [win] [lo] [hi]
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parent.parent
from ffmpeg_path import FFMPEG  # 跨平台解析（CHEM_FFMPEG → .venv → PATH）


def load_audio(path: Path, sr: int = 22050) -> np.ndarray:
    cmd = [str(FFMPEG), "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def main() -> None:
    src = Path(sys.argv[1]).resolve()
    win = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
    lo = float(sys.argv[3]) if len(sys.argv) > 3 else 65.0
    hi = float(sys.argv[4]) if len(sys.argv) > 4 else 95.0

    sr = 22050
    y = load_audio(src, sr)
    hop = 512
    _, _, Z = signal.stft(y, fs=sr, nperseg=2048, noverlap=2048 - hop, boundary=None, padded=False)
    logmag = np.log1p(100.0 * np.abs(Z))
    flux = np.maximum(0.0, np.diff(logmag, axis=1)).sum(axis=0)
    flux = np.concatenate([[0.0], flux])
    dt = hop / sr
    duration = len(y) / sr

    print(f"时长 {duration:.2f}s，窗口 {win:.0f}s")
    rows = []
    for start in np.arange(0.0, duration - win + 0.01, win):
        seg = flux[int(start / dt) : int((start + win) / dt)]
        if len(seg) < 100:
            continue
        ac = signal.correlate(seg, seg, mode="full", method="fft")[len(seg) - 1 :]
        ac = ac / (ac[0] + 1e-12)
        best_score, best_bpm = -1.0, 0.0
        for bpm in np.arange(lo, hi, 0.02):
            lag = 60.0 / bpm / dt
            score = 0.0
            for k in (1, 2, 3, 4):
                idx = k * lag
                i0 = int(np.floor(idx))
                frac = idx - i0
                if i0 + 1 < len(ac):
                    score += (1.0 - frac) * ac[i0] + frac * ac[i0 + 1]
            if score > best_score:
                best_score, best_bpm = score, float(bpm)
        rms = float(np.sqrt(np.mean(y[int(start * sr) : int((start + win) * sr)] ** 2)))
        rows.append((start, best_bpm, rms))
        print(f"  {start:6.1f}–{start + win:6.1f}s  最佳 BPM {best_bpm:6.2f}  能量 {rms:.3f}")

    bpms = [b for _, b, _ in rows]
    print(f"\n速度范围 {min(bpms):.2f}–{max(bpms):.2f} BPM，标准差 {np.std(bpms):.3f}")


if __name__ == "__main__":
    main()
