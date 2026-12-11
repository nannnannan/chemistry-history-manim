# -*- coding: utf-8 -*-
"""beat_grid.py — 精修速度、重建节拍网格，并确定强拍相位、段落边界与残余漂移。

用法：
    .venv\\Scripts\\python.exe tools\\beat_grid.py output\\audio\\song.mp3 output\\audio\\grid.json [初始BPM]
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
    cmd = [str(FFMPEG), "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def band_flux(y: np.ndarray, sr: int, f_lo: float, f_hi: float, hop: int = 512, n_fft: int = 2048):
    f, t, Z = signal.stft(y, fs=sr, nperseg=n_fft, noverlap=n_fft - hop, boundary=None, padded=False)
    band = (f >= f_lo) & (f <= f_hi)
    mag = np.abs(Z[band])
    logmag = np.log1p(100.0 * mag)
    flux = np.maximum(0.0, np.diff(logmag, axis=1)).sum(axis=0)
    flux = np.concatenate([[0.0], flux])
    return t, flux


def refine_tempo(t: np.ndarray, flux: np.ndarray, duration: float, bpm_guess: float):
    """在 bpm_guess ±1.5 内以 0.002 BPM 步长做梳状能量搜索，返回 (bpm, phase)。"""
    best = (-1.0, bpm_guess, 0.0)
    for bpm in np.arange(bpm_guess - 1.5, bpm_guess + 1.5001, 0.002):
        period = 60.0 / bpm
        n_beats = int(duration / period)
        phases = np.arange(0.0, period, 0.004)
        k = np.arange(n_beats)
        grid = phases[:, None] + k[None, :] * period
        vals = np.interp(grid.ravel(), t, flux, left=0.0, right=0.0).reshape(grid.shape)
        scores = vals.sum(axis=1)
        idx = int(np.argmax(scores))
        if scores[idx] > best[0]:
            best = (float(scores[idx]), float(bpm), float(phases[idx]))
    return best[1], best[2]


def sample_at(t: np.ndarray, flux: np.ndarray, times: np.ndarray, half_window: float = 0.05):
    out = np.zeros(len(times))
    for i, x in enumerate(times):
        mask = (t >= x - half_window) & (t <= x + half_window)
        if mask.any():
            out[i] = float(flux[mask].max())
    return out


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    src = Path(sys.argv[1]).resolve()
    out_json = Path(sys.argv[2]).resolve()
    bpm_guess = float(sys.argv[3]) if len(sys.argv) > 3 else 80.0

    sr = 22050
    y = load_audio(src, sr)
    duration = len(y) / sr

    t_full, flux_full = band_flux(y, sr, 40.0, 8000.0)
    t_low, flux_low = band_flux(y, sr, 25.0, 160.0)

    bpm, phase = refine_tempo(t_full, flux_full, duration, bpm_guess)
    period = 60.0 / bpm
    beats = np.arange(phase, duration, period)

    bass_at_beats = sample_at(t_low, flux_low, beats)
    phase_scores = [float(bass_at_beats[p::4].sum()) for p in range(4)]
    downbeat_phase = int(np.argmax(phase_scores))
    downbeats = beats[downbeat_phase::4]

    drift = []
    for start in np.arange(0.0, duration - 30.0, 30.0):
        mask = (t_full >= start) & (t_full < start + 30.0)
        if not mask.any():
            continue
        seg_flux = flux_full[mask]
        seg_t = t_full[mask]
        best_off, best_score = 0.0, -1.0
        for off in np.arange(-0.25, 0.2501, 0.004):
            times = beats + off
            times = times[(times >= start) & (times < start + 30.0)]
            if len(times) == 0:
                continue
            score = float(np.interp(times, seg_t, seg_flux).sum())
            if score > best_score:
                best_score, best_off = score, float(off)
        drift.append([float(start), round(best_off, 3)])

    hop = int(0.5 * sr)
    rms = np.array([np.sqrt(np.mean(y[i : i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
    rms = rms / rms.max()
    smooth = np.convolve(rms, np.ones(4) / 4.0, mode="same")
    jumps = np.diff(smooth)
    top = np.argsort(np.abs(jumps))[::-1][:14]
    boundaries = sorted(float(i + 1) * 0.5 for i in top)

    data = {
        "duration": duration,
        "bpm": bpm,
        "beat_period": period,
        "bar": 4 * period,
        "phase": phase,
        "downbeat_phase": downbeat_phase,
        "phase_scores": [round(s, 1) for s in phase_scores],
        "beats": [round(float(b), 4) for b in beats],
        "downbeats": [round(float(b), 4) for b in downbeats],
        "drift_30s": drift,
        "section_boundaries_0p5s": boundaries,
    }
    out_json.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"refined bpm = {bpm:.3f}   beat = {period:.4f} s   bar = {4 * period:.4f} s   phase = {phase:.3f} s")
    print(f"downbeat phase = {downbeat_phase}   scores = {[round(s, 1) for s in phase_scores]}")
    print(f"beats = {len(beats)}   downbeats = {len(downbeats)}")
    print("first downbeats: " + ", ".join(f"{b:.2f}" for b in downbeats[:12]))
    print("residual drift per 30 s window (s):")
    print("  " + "  ".join(f"{int(a)}s:{b:+.3f}" for a, b in drift))
    print("section boundaries: " + ", ".join(f"{b:.1f}" for b in boundaries))


if __name__ == "__main__":
    main()
