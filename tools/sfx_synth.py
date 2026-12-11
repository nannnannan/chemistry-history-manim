# -*- coding: utf-8 -*-
"""sfx_synth.py — 代码合成的物理拟音（numpy / scipy，无任何外部素材依赖）。

所有音效返回 float32 立体声数组 (N, 2)，采样率 SR = 48 kHz。
名称与 vfx / common.cue() 的约定一致：
  tick blip roll chime ping sub crack stamp whoosh riser boom shimmer

用法（模块）：
    from sfx_synth import render
    snd = render("chime", pitch=1.0)
"""

from __future__ import annotations

import inspect

import numpy as np
from scipy import signal

SR = 48000
_rng = np.random.default_rng(2026)


def _t(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def _stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """单声道 → 立体声（等功率声像，pan ∈ [-1, 1]）。"""
    ang = (pan + 1.0) * np.pi / 4.0
    return np.stack([mono * np.cos(ang), mono * np.sin(ang)], axis=1).astype(np.float32)


def _norm(x: np.ndarray, peak: float = 0.85) -> np.ndarray:
    m = float(np.max(np.abs(x))) if len(x) else 0.0
    return (x * (peak / m)).astype(np.float32) if m > 1e-9 else x.astype(np.float32)


def _svf_bandpass(x: np.ndarray, fc: np.ndarray, q: float = 1.4) -> np.ndarray:
    """Chamberlin 状态变量带通滤波（中心频率逐样本变化，用于扫频）。"""
    low = band = 0.0
    out = np.empty_like(x)
    f = 2.0 * np.sin(np.pi * np.minimum(fc, SR / 6.5) / SR)
    damp = 1.0 / q
    for i in range(len(x)):
        low += f[i] * band
        high = x[i] - low - damp * band
        band += f[i] * high
        out[i] = band
    return out


# ───────────────────────────── 滴答 / 脉冲 ─────────────────────────────
def tick(pitch: float = 1.0, **_) -> np.ndarray:
    """滴答 / 晶振脉冲：3.2 kHz 正弦短脉冲（35 ms）+ 极短点击。"""
    t = _t(0.06)
    body = np.sin(2 * np.pi * 3200.0 * pitch * t) * np.exp(-t / 0.012)
    click = np.exp(-t / 0.0015) * 0.6
    return _stereo(body + click)


def blip(pitch: float = 1.0, **_) -> np.ndarray:
    """短促电子音：1.2 kHz → 1.9 kHz 上扫（快闪蒙太奇 / 年代跳动）。"""
    t = _t(0.09)
    f = np.linspace(1200.0 * pitch, 1900.0 * pitch, len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-t / 0.03) * (1.0 - np.exp(-t / 0.002))
    return _stereo(np.sin(ph) * env)


def roll(dur: float = 1.0, **_) -> np.ndarray:
    """数值滚动：一串先密后疏、音高微升的滴答。"""
    times, t, gap = [], 0.0, 0.035
    while t < dur:
        times.append(t)
        gap *= 1.12
        t += gap
    out = np.zeros((int((dur + 0.12) * SR), 2), dtype=np.float32)
    for i, x in enumerate(times):
        s = tick(pitch=1.0 + 0.02 * i)
        i0 = int(x * SR)
        out[i0 : i0 + len(s)] += s
    return out


# ───────────────────────────── 共鸣 / 定格 ─────────────────────────────
def chime(f: float = 1568.0, dur: float = 1.6, **_) -> np.ndarray:
    """清脆光子 / 玻璃共鸣：非谐泛音叠加（钟形），右声道带 6 ms 延迟展宽。"""
    t = _t(dur)
    mono = np.zeros_like(t)
    for k, (ratio, amp, tau) in enumerate(
        ((1.0, 1.0, 0.55), (2.76, 0.45, 0.32), (5.40, 0.25, 0.20), (8.93, 0.12, 0.12))
    ):
        fr = f * ratio
        if fr > 0.45 * SR:
            continue
        mono += amp * np.sin(2 * np.pi * fr * t + k) * np.exp(-t / tau)
    mono *= 1.0 - np.exp(-t / 0.0015)
    delay = int(0.003 * SR)
    right = np.concatenate([np.zeros(delay), mono[:-delay]]) * 0.3 + mono * 0.7
    return _norm(np.stack([mono, right], axis=1), 0.8)


def ping(f: float = 2637.0, dur: float = 0.7, **_) -> np.ndarray:
    """高频定格音（键角显现 / 读数定格）。"""
    t = _t(dur)
    w = (
        np.sin(2 * np.pi * f * t)
        + 0.35 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t / 0.08)
    ) * np.exp(-t / 0.16) * (1.0 - np.exp(-t / 0.001))
    return _stereo(w)


# ───────────────────────────── 冲击 / 崩裂 ─────────────────────────────
def sub(dur: float = 1.3, f0: float = 95.0, f1: float = 38.0, **_) -> np.ndarray:
    """低频冲击：95→38 Hz 下扫正弦 + 噪声瞬态 + 软饱和。"""
    t = _t(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.12)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.42)
    noise = _rng.standard_normal(len(t)) * np.exp(-t / 0.012) * 0.5
    sos = signal.butter(2, 1800, "low", fs=SR, output="sos")
    noise = signal.sosfilt(sos, noise)
    x = np.tanh(1.6 * (body + noise)) * (1.0 - np.exp(-t / 0.002))
    return _stereo(x)


def crack(dur: float = 0.42, **_) -> np.ndarray:
    """崩裂：多重微脉冲 + 2.8–9 kHz 带通噪声 + 玻璃共振泛音。"""
    t = _t(dur)
    n = len(t)
    x = np.zeros(n)
    for _ in range(9):
        i0 = int(_rng.uniform(0.0, 0.09) * SR)
        x[i0:] += _rng.standard_normal(n - i0) * np.exp(-t[: n - i0] / 0.004) * _rng.uniform(0.4, 1.0)
    sos = signal.butter(2, [2800, 9000], "band", fs=SR, output="sos")
    x = signal.sosfilt(sos, x)
    for f in (3400.0, 4700.0, 6200.0, 7800.0):
        x += (
            0.18
            * np.sin(2 * np.pi * f * t + _rng.uniform(0, 2 * np.pi))
            * np.exp(-t / 0.06)
            * (1.0 - np.exp(-t / 0.0008))
        )
    return _stereo(np.tanh(1.2 * x))


def stamp(dur: float = 0.36, **_) -> np.ndarray:
    """印章砸下：短促低频闷响 + 金属敲击泛音 + 点击。"""
    t = _t(dur)
    f = 130.0 * np.exp(-t / 0.05) + 60.0
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07)
    metal = np.zeros_like(t)
    for fr, amp, tau in ((910.0, 0.35, 0.05), (1480.0, 0.25, 0.04), (2350.0, 0.18, 0.03), (3620.0, 0.10, 0.02)):
        metal += amp * np.sin(2 * np.pi * fr * t) * np.exp(-t / tau)
    click = _rng.standard_normal(len(t)) * np.exp(-t / 0.002) * 0.4
    return _stereo(np.tanh(1.3 * (thump + metal + click)))


def boom(dur: float = 2.2, **_) -> np.ndarray:
    """片名 / 终幕爆发：低频冲击 + 宽频爆裂 + 长尾。"""
    t = _t(dur)
    low = sub(dur=dur)[:, 0]
    burst = _rng.standard_normal(len(t)) * np.exp(-t / 0.09)
    sos = signal.butter(2, 5000, "low", fs=SR, output="sos")
    burst = signal.sosfilt(sos, burst) * 0.45
    tail = np.sin(2 * np.pi * 48.0 * t) * np.exp(-t / 0.9) * 0.5
    return _stereo(np.tanh(1.4 * (low + burst + tail)))


# ───────────────────────────── 扫频 / 铺底 ─────────────────────────────
def whoosh(dur: float = 0.7, f_lo: float = 220.0, f_hi: float = 2600.0, **_) -> np.ndarray:
    """低频扫频过门：带通噪声，中心频率指数上扫，钟形包络，左右声道独立。"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    fc = f_lo * (f_hi / f_lo) ** (t / dur)
    env = np.sin(np.pi * (t / dur)) ** 1.6
    # 两级级联带通：收窄高频频带，让扫频更"暗"、更有低频推进感
    left = _svf_bandpass(_svf_bandpass(_rng.standard_normal(n), fc, q=1.2), fc, q=1.2) * env
    right = (
        _svf_bandpass(_svf_bandpass(_rng.standard_normal(n), fc * 1.08, q=1.2), fc * 1.08, q=1.2)
        * env
    )
    return _norm(np.stack([left, right], axis=1), 0.8)


def riser(dur: float = 3.2, **_) -> np.ndarray:
    """上升扫频：噪声上扫 + 上行正弦 + 加速颤音，音量按平方上升，末尾 20 ms 收口。"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    fc = 300.0 * (9000.0 / 300.0) ** (u ** 1.3)
    f = 180.0 * (1800.0 / 180.0) ** (u ** 1.5)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    trem = 1.0 + 0.25 * np.sin(2 * np.pi * (4.0 + 10.0 * u) * t)
    env = u ** 2.2
    left = (_svf_bandpass(_rng.standard_normal(n), fc, q=2.0) * 0.6 + tone) * env * trem
    right = (_svf_bandpass(_rng.standard_normal(n), fc * 1.05, q=2.0) * 0.6 + tone) * env * trem
    k = int(0.02 * SR)
    left[-k:] *= np.linspace(1.0, 0.0, k)
    right[-k:] *= np.linspace(1.0, 0.0, k)
    return _norm(np.stack([left, right], axis=1), 0.85)


def shimmer(dur: float = 2.6, **_) -> np.ndarray:
    """星尘闪烁：3.2–7.6 kHz 正弦簇，各自缓慢拍频，随机声像，慢起音。"""
    t = _t(dur)
    left = np.zeros_like(t)
    right = np.zeros_like(t)
    for _ in range(14):
        f = _rng.uniform(3200.0, 7600.0)
        ph = _rng.uniform(0.0, 2 * np.pi)
        w = np.sin(2 * np.pi * f * t + ph) * (
            0.5 + 0.5 * np.sin(2 * np.pi * _rng.uniform(0.6, 2.2) * t + ph)
        )
        pan = _rng.uniform(-0.8, 0.8)
        left += w * (1.0 - pan) / 2.0
        right += w * (1.0 + pan) / 2.0
    env = (1.0 - np.exp(-t / 0.5)) * np.exp(-t / 1.1)
    return _norm(np.stack([left, right], axis=1) * env[:, None], 0.6)


PRESETS = {
    "tick": tick,
    "blip": blip,
    "roll": roll,
    "chime": chime,
    "ping": ping,
    "sub": sub,
    "crack": crack,
    "stamp": stamp,
    "whoosh": whoosh,
    "riser": riser,
    "boom": boom,
    "shimmer": shimmer,
}

# 各音效在混音里的默认增益（相对 BGM 的听感平衡）
DEFAULT_GAIN = {
    "tick": 0.46,
    "blip": 0.52,
    "roll": 0.44,
    "chime": 0.52,
    "ping": 0.48,
    "sub": 0.85,
    "crack": 0.68,
    "stamp": 0.72,
    "whoosh": 0.72,
    "riser": 0.62,
    "boom": 0.95,
    "shimmer": 0.52,
}


def render(name: str, **meta) -> np.ndarray:
    """按名称合成音效；meta 只传该音效函数接受的参数（pitch / dur / f / n 等）。

    特殊处理：tick 带 n>1 时渲染成 n 个音高递增的滴答（扫描 / 瀑布流点亮）。
    """
    if name not in PRESETS:
        raise KeyError(f"未知 SFX：{name}（可用：{sorted(PRESETS)}）")
    fn = PRESETS[name]
    if name == "tick" and int(meta.get("n", 1)) > 1:
        n = int(meta["n"])
        gap = float(meta.get("gap", 0.07))
        out = np.zeros((int((n * gap + 0.12) * SR), 2), dtype=np.float32)
        for i in range(n):
            s = tick(pitch=1.0 + 0.5 * i / max(n - 1, 1))
            i0 = int(i * gap * SR)
            out[i0 : i0 + len(s)] += s
        return out
    params = inspect.signature(fn).parameters
    kwargs = {k: v for k, v in meta.items() if k in params and k != "_"}
    return fn(**kwargs)


if __name__ == "__main__":
    # 自检：打印每个音效的时长与峰值
    for key in PRESETS:
        s = render(key)
        print(f"{key:8s} {len(s) / SR:5.2f}s  peak {float(np.abs(s).max()):.2f}")
