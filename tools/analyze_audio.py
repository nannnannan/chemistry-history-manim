# -*- coding: utf-8 -*-
"""analyze_audio.py — 配乐节拍分析（为卡点建立节拍网格）。

用法：
    .venv\\Scripts\\python.exe tools\\analyze_audio.py output\\audio\\song.mp3 output\\audio\\beats.json

输出：
  - 时长、首个有效起音时刻
  - 估计速度 BPM（谱通量自相关 + 对数正态先验）
  - 节拍网格（等间隔，微调相位使起音能量最大）
  - 每 2 秒的 RMS 能量曲线（用于判断段落结构）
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


def load_audio(path: Path, sr: int = 22050) -> np.ndarray:
    cmd = [
        str(FFMPEG),
        "-v",
        "error",
        "-i",
        str(path),
        "-ac",
        "1",
        "-ar",
        str(sr),
        "-f",
        "f32le",
        "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def onset_envelope(y: np.ndarray, sr: int, hop: int = 512, n_fft: int = 2048):
    _, t, Z = signal.stft(y, fs=sr, nperseg=n_fft, noverlap=n_fft - hop, boundary=None, padded=False)
    mag = np.abs(Z)
    logmag = np.log1p(100.0 * mag)
    flux = np.maximum(0.0, np.diff(logmag, axis=1)).sum(axis=0)
    flux = np.concatenate([[0.0], flux])
    flux = flux - signal.medfilt(flux, 31)
    flux = np.maximum(flux, 0.0)
    dt = hop / sr
    return t, flux, dt


def estimate_tempo(flux: np.ndarray, dt: float, lo: float = 55.0, hi: float = 190.0) -> float:
    n = len(flux)
    ac = signal.correlate(flux, flux, mode="full", method="fft")[n - 1 :]
    ac = ac / (ac[0] + 1e-12)
    best_score, best_bpm = -1.0, 100.0
    for bpm in np.arange(lo, hi, 0.02):
        lag = 60.0 / bpm / dt
        score = 0.0
        for k in (1, 2, 3, 4):
            idx = k * lag
            i0 = int(np.floor(idx))
            frac = idx - i0
            if i0 + 1 < len(ac):
                score += (1.0 - frac) * ac[i0] + frac * ac[i0 + 1]
        score *= np.exp(-0.5 * (np.log2(bpm / 95.0) / 0.7) ** 2)
        if score > best_score:
            best_score, best_bpm = score, float(bpm)
    return best_bpm


def beat_grid(flux: np.ndarray, dt: float, bpm: float) -> np.ndarray:
    period = 60.0 / bpm / dt
    best_score, best_phase = -1.0, 0.0
    for phase in np.linspace(0.0, period, 400, endpoint=False):
        idx = np.round(np.arange(phase, len(flux), period)).astype(int)
        idx = idx[idx < len(flux)]
        score = float(flux[idx].sum())
        if score > best_score:
            best_score, best_phase = score, float(phase)
    return np.arange(best_phase, len(flux), period) * dt


def rms_profile(y: np.ndarray, sr: int, win: float = 2.0):
    step = int(win * sr)
    out = []
    for start in range(0, len(y) - step, step):
        seg = y[start : start + step]
        out.append((start / sr, float(np.sqrt(np.mean(seg**2)))))
    return out


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    src = Path(sys.argv[1]).resolve()
    dst = Path(sys.argv[2]).resolve()
    sr = 22050
    y = load_audio(src, sr)
    duration = len(y) / sr

    t, flux, dt = onset_envelope(y, sr)
    bpm = estimate_tempo(flux, dt)
    beats = beat_grid(flux, dt, bpm)

    threshold = 0.25 * float(np.percentile(flux, 99))
    first_onset = float(t[int(np.argmax(flux > threshold))])

    profile = rms_profile(y, sr, 2.0)
    peak = max(v for _, v in profile)

    data = {
        "source": str(src),
        "duration": duration,
        "bpm": bpm,
        "beat_period": 60.0 / bpm,
        "first_onset": first_onset,
        "beats": [round(float(b), 4) for b in beats],
        "rms_2s": [[round(a, 2), round(v / peak, 4)] for a, v in profile],
    }
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"duration      = {duration:.2f} s")
    print(f"bpm           = {bpm:.2f}  (beat period {60.0 / bpm:.4f} s)")
    print(f"first onset   = {first_onset:.2f} s")
    print(f"beats         = {len(beats)}  first 12: {[round(float(b), 2) for b in beats[:12]]}")
    print("rms profile (per 2 s, normalized):")
    line = []
    for a, v in data["rms_2s"]:
        line.append(f"{int(a):3d}s:{v:.2f}")
    for i in range(0, len(line), 10):
        print("  " + "  ".join(line[i : i + 10]))


if __name__ == "__main__":
    main()
