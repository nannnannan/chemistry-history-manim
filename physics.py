# -*- coding: utf-8 -*-
"""
physics.py — 《化学之美》真实物理计算模块（NumPy / SciPy）

全部公式均为解析式，禁止“手画假波形”：
  - 氢原子径向波函数 R_nl(r)、径向概率密度 P_nl(r) = r^2 |R_nl(r)|^2
  - 氢原子实球谐函数与完整波函数 psi_nlm(r, theta, phi)
  - 固定种子蒙特卡洛拒绝采样（电子云点云）
  - 库仑排斥散射双曲线轨道（散射角 theta = 2 arctan(k/b)，按物理时间参数化）
  - Morse 势能曲线 V(R) = De (1 - e^{-a(R-Re)})^2 - De
  - 巴尔末系谱线波长与能级、可见光波长 → sRGB 近似
"""

from __future__ import annotations

import numpy as np
from scipy.special import eval_genlaguerre, gammaln, lpmv

# ───────────────────────────── 物理常数 ─────────────────────────────
RYDBERG_EV = 13.605693122994  # 氢原子基态电离能 (eV)
R_INF_M = 1.0973731568e7  # 里德伯常数（无穷质量，m^-1）
R_H_M = 1.0967758e7  # 氢原子里德伯常数（已含电子折合质量，m^-1）
A0_ANGSTROM = 0.529177210903  # 玻尔半径 (Å)
H2_MORSE = {"De": 4.75, "a": 1.94, "Re": 0.74}  # H2: eV, Å^-1, Å
H2_ZETA = 1.197  # H2 成键分子轨道的 1s 有效指数（变分最优值）


# ───────────────────────────── 玻尔模型 ─────────────────────────────
def bohr_energy(n) -> np.ndarray:
    """玻尔能级 E_n = -13.6 eV / n^2。"""
    return -RYDBERG_EV / np.asarray(n, dtype=float) ** 2


def bohr_radius(n) -> np.ndarray:
    """玻尔轨道半径 r_n = n^2 a0（原子单位）。"""
    return np.asarray(n, dtype=float) ** 2


def photon_energy(n_from: int, n_to: int) -> float:
    """跃迁 n_from → n_to 释放的光子能量 (eV)，向下跃迁为正。"""
    return float(bohr_energy(n_to) - bohr_energy(n_from))


def rydberg_wavelength(n_from: int, n_to: int = 2, rydberg: float = R_H_M) -> float:
    """里德伯公式给出氢原子跃迁波长 (nm)。默认使用氢原子里德伯常数 R_H。"""
    inv = rydberg * (1.0 / n_to**2 - 1.0 / n_from**2)
    return 1e9 / inv


# ───────────────────────────── 巴尔末系与可见光颜色 ─────────────────────────────
BALMER_HEX = {
    3: "#FF2A2A",  # Hα 656 nm
    4: "#00E5FF",  # Hβ 486 nm
    5: "#3B4BFF",  # Hγ 434 nm
    6: "#7A28FF",  # Hδ 410 nm
}
BALMER_NAMES = {3: "Hα", 4: "Hβ", 5: "Hγ", 6: "Hδ"}


def air_wavelength(vacuum_nm: float) -> float:
    """真空波长 → 标准空气波长（Edlén / IAU 色散公式）。

    n_air = 1 + 1e-8 * (8342.54 + 2406147 / (130 - s^2) + 15998 / (38.9 - s^2))，s = 1 / lambda_vac(μm)。
    """
    sigma2 = (1000.0 / float(vacuum_nm)) ** 2
    n_air = 1.0 + 1e-8 * (8342.54 + 2406147.0 / (130.0 - sigma2) + 15998.0 / (38.9 - sigma2))
    return float(vacuum_nm) / n_air


def balmer_lines() -> list:
    """巴尔末可见光系（n = 3,4,5,6 → 2）：真实波长 + 规定 HEX 色值。

    wavelength_nm 为实验室常用的标准空气波长（Hα 656.28 / Hβ 486.13 / Hγ 434.05 / Hδ 410.17 nm），
    wavelength_vacuum_nm 为里德伯公式给出的真空波长。
    """
    lines = []
    for n in (3, 4, 5, 6):
        vac = rydberg_wavelength(n, 2)
        lines.append(
            {
                "n": n,
                "name": BALMER_NAMES[n],
                "wavelength_nm": air_wavelength(vac),
                "wavelength_vacuum_nm": vac,
                "hex": BALMER_HEX[n],
                "energy_ev": photon_energy(n, 2),
            }
        )
    return lines


def wavelength_to_rgb(nm: float) -> tuple:
    """可见光波长 → sRGB 近似（Bruton 2006），返回 (r, g, b) ∈ [0,1]。"""
    w = float(np.clip(nm, 380.0, 750.0))
    if w < 440:
        r, g, b = -(w - 440.0) / 60.0, 0.0, 1.0
    elif w < 490:
        r, g, b = 0.0, (w - 440.0) / 50.0, 1.0
    elif w < 510:
        r, g, b = 0.0, 1.0, -(w - 510.0) / 20.0
    elif w < 580:
        r, g, b = (w - 510.0) / 70.0, 1.0, 0.0
    elif w < 645:
        r, g, b = 1.0, -(w - 645.0) / 75.0, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0
    if w < 420:
        factor = 0.3 + 0.7 * (w - 380.0) / 40.0
    elif w < 700:
        factor = 1.0
    else:
        factor = 0.3 + 0.7 * (750.0 - w) / 50.0
    return tuple(float(np.clip(c * factor, 0.0, 1.0)) for c in (r, g, b))


def wavelength_to_hex(nm: float) -> str:
    r, g, b = wavelength_to_rgb(nm)
    return "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in (r, g, b))


# ───────────────────────────── 氢原子波函数 ─────────────────────────────
def radial_wavefunction(n: int, l: int, r) -> np.ndarray:
    """氢原子径向波函数 R_nl(r)（原子单位 a0 = 1）。

    R_nl(r) = sqrt((2/n)^3 (n-l-1)! / (2n (n+l)!)) e^{-rho/2} rho^l L^{2l+1}_{n-l-1}(rho),
    rho = 2r/n.
    """
    r = np.asarray(r, dtype=float)
    norm = np.sqrt((2.0 / n) ** 3 * np.exp(gammaln(n - l) - gammaln(n + l + 1)) / (2.0 * n))
    rho = 2.0 * r / n
    return norm * np.exp(-rho / 2.0) * rho**l * eval_genlaguerre(n - l - 1, 2 * l + 1, rho)


def radial_probability(n: int, l: int, r) -> np.ndarray:
    """径向概率密度 P_nl(r) = r^2 |R_nl(r)|^2（满足 ∫ P dr = 1）。"""
    r = np.asarray(r, dtype=float)
    return (r**2) * np.abs(radial_wavefunction(n, l, r)) ** 2


def radial_nodes(n: int, l: int) -> int:
    """径向节点数 = n - l - 1。"""
    return n - l - 1


def spherical_harmonic_real(l: int, m: int, theta, phi) -> np.ndarray:
    """归一化实球谐函数。theta 为极角（与 z 轴夹角），phi 为方位角。"""
    theta = np.asarray(theta, dtype=float)
    phi = np.asarray(phi, dtype=float)
    absm = abs(m)
    norm = np.sqrt(
        (2 * l + 1) / (4.0 * np.pi) * np.exp(gammaln(l - absm + 1) - gammaln(l + absm + 1))
    )
    P = lpmv(absm, l, np.cos(theta))
    if m == 0:
        return norm * P
    if m > 0:
        return np.sqrt(2.0) * norm * P * np.cos(absm * phi)
    return np.sqrt(2.0) * norm * P * np.sin(absm * phi)


def hydrogen_psi(n: int, l: int, m: int, xyz) -> np.ndarray:
    """氢原子实轨道波函数 psi_nlm(x, y, z)（原子单位）。xyz 末维为 3。"""
    xyz = np.asarray(xyz, dtype=float)
    r = np.linalg.norm(xyz, axis=-1)
    safe_r = np.maximum(r, 1e-12)
    theta = np.arccos(np.clip(xyz[..., 2] / safe_r, -1.0, 1.0))
    phi = np.arctan2(xyz[..., 1], xyz[..., 0])
    return radial_wavefunction(n, l, r) * spherical_harmonic_real(l, m, theta, phi)


def hydrogen_density(n: int, l: int, m: int, xyz) -> np.ndarray:
    """|psi_nlm|^2。"""
    return np.abs(hydrogen_psi(n, l, m, xyz)) ** 2


def _radial_r_max(n: int, l: int, tail: float = 1e-4) -> float:
    """径向分布尾概率小于 tail 的截断半径（用于采样包围盒）。"""
    r = np.linspace(0.0, 60.0 * n, 60001)
    P = radial_probability(n, l, r)
    cdf = np.cumsum(P)
    cdf = cdf / cdf[-1]
    idx = int(np.searchsorted(cdf, 1.0 - tail))
    return float(r[min(idx, len(r) - 1)])


def _radial_inverse_cdf(n: int, l: int, r_max: float, n_grid: int = 40001):
    r = np.linspace(0.0, r_max, n_grid)
    P = radial_probability(n, l, r)
    cdf = np.cumsum(P)
    cdf = cdf / cdf[-1]
    return r, cdf


def sample_orbital(
    n: int,
    l: int,
    m: int,
    n_points: int,
    seed: int = 42,
    r_max: float | None = None,
    method: str = "radial_angular",
):
    """固定种子蒙特卡洛拒绝采样 |psi_nlm|^2。

    method="radial_angular"（默认）：径向按精确逆分布取样，角向在球面上均匀提议后
        以 |Y_lm|^2 / max|Y_lm|^2 做拒绝采样 —— 采样结果严格服从 |psi_nlm|^2。
    method="full3d"：在立方包围盒内均匀提议、以 |psi|^2 / max|psi|^2 做三维拒绝采样。

    返回 (xyz[N,3], psi[N], density[N])，单位为玻尔半径 a0。
    """
    rng = np.random.default_rng(seed)
    if r_max is None:
        r_max = _radial_r_max(n, l)

    if method == "full3d":
        grid = np.linspace(-r_max, r_max, 101)
        X, Y, Z = np.meshgrid(grid, grid, grid, indexing="ij")
        d_max = float(hydrogen_density(n, l, m, np.stack([X, Y, Z], axis=-1)).max()) * 1.02
        out = np.zeros((0, 3))
        batch = 20000
        while len(out) < n_points:
            cand = rng.uniform(-r_max, r_max, size=(batch, 3))
            prob = hydrogen_density(n, l, m, cand) / d_max
            keep = rng.uniform(0.0, 1.0, size=batch) < prob
            out = np.vstack([out, cand[keep]])
        xyz = out[:n_points]
        psi = hydrogen_psi(n, l, m, xyz)
        return xyz, psi, psi**2

    # 径向：精确逆分布（r 与角度独立，角向拒绝不影响径向分布）
    r_grid, cdf = _radial_inverse_cdf(n, l, r_max)

    # 角向：球面均匀提议 + 拒绝采样（循环补采直到凑满 n_points）
    th_grid = np.linspace(0.0, np.pi, 721)
    ph_grid = np.linspace(0.0, 2.0 * np.pi, 721)
    TH, PH = np.meshgrid(th_grid, ph_grid, indexing="ij")
    y_max = float(np.abs(spherical_harmonic_real(l, m, TH, PH)).max()) ** 2 * 1.02

    acc_r, acc_theta, acc_phi = [], [], []
    count = 0
    while count < n_points:
        batch = max(8192, 2 * n_points)
        u_r = rng.uniform(0.0, 1.0, size=batch)
        cos_t = rng.uniform(-1.0, 1.0, size=batch)
        phi_b = rng.uniform(0.0, 2.0 * np.pi, size=batch)
        theta_b = np.arccos(cos_t)
        keep = rng.uniform(0.0, 1.0, size=batch) < (
            np.abs(spherical_harmonic_real(l, m, theta_b, phi_b)) ** 2 / y_max
        )
        acc_r.append(np.interp(u_r[keep], cdf, r_grid))
        acc_theta.append(theta_b[keep])
        acc_phi.append(phi_b[keep])
        count = sum(len(x) for x in acc_r)
    r = np.concatenate(acc_r)[:n_points]
    theta = np.concatenate(acc_theta)[:n_points]
    phi = np.concatenate(acc_phi)[:n_points]
    xyz = np.column_stack(
        [r * np.sin(theta) * np.cos(phi), r * np.sin(theta) * np.sin(phi), r * np.cos(theta)]
    )
    psi = hydrogen_psi(n, l, m, xyz)
    return xyz, psi, psi**2


# ───────────────────────────── 库仑散射 ─────────────────────────────
def coulomb_scattering_angle(b: float, k: float = 1.0) -> float:
    """库仑排斥散射角 theta = 2 arctan(k / |b|)（弧度）。k = Z1 Z2 e^2 / (4 pi eps0 * 2E)。"""
    return float(2.0 * np.arctan(k / max(abs(b), 1e-12)))


def coulomb_trajectory(
    b: float,
    k: float = 1.0,
    x_min: float = -8.0,
    x_max: float = np.inf,
    y_max: float = 4.0,
    n_points: int = 240,
    dense: int = 8000,
):
    """真实库仑排斥散射双曲线轨道。

    原子核位于原点，粒子自 x = x_min 沿 +x 方向入射，入射直线为 y = b。
    轨道极坐标形式：r(phi) = p / (e cos(phi) - 1)，其中 p = b^2 / k，e = sqrt(1 + (b/k)^2)。
    返回 (xy[N,2], t[N])：按物理时间均匀重采样（近核处加速，v = v0 sqrt(1 + 2k/r)），
    并裁剪到 x_min <= x <= x_max 且 |y| <= y_max 的屏幕范围。
    """
    b_abs = max(abs(b), 0.02 * k)
    ecc = np.sqrt(1.0 + (b_abs / k) ** 2)
    phi_max = float(np.arccos(1.0 / ecc))
    p = b_abs**2 / k
    eps = 1e-4
    phi = np.linspace(-phi_max + eps, phi_max - eps, dense)
    r = p / (ecc * np.cos(phi) - 1.0)
    psi = phi_max - np.pi
    x = r * np.cos(psi + phi)
    y = r * np.sin(psi + phi)
    if b >= 0:
        y = -y  # b > 0（从核上方掠过）时取镜像，使入射直线为 y = +b

    inside = (x >= x_min) & (x <= x_max) & (np.abs(y) <= y_max)
    idx = np.flatnonzero(inside)
    if len(idx) == 0:
        return np.zeros((0, 2)), np.zeros(0)
    i0 = int(idx[0])
    after = np.flatnonzero(~inside[i0:])
    i1 = i0 + int(after[0]) - 1 if len(after) else len(inside) - 1
    x, y, r = x[i0 : i1 + 1], y[i0 : i1 + 1], r[i0 : i1 + 1]

    ds = np.hypot(np.diff(x), np.diff(y))
    v = np.sqrt(1.0 + 2.0 * k / np.maximum(r, 1e-6))
    dt = ds / (0.5 * (v[1:] + v[:-1]))
    t = np.concatenate([[0.0], np.cumsum(dt)])
    if t[-1] <= 0:
        return np.zeros((0, 2)), np.zeros(0)
    t_new = np.linspace(0.0, t[-1], n_points)
    return np.column_stack([np.interp(t_new, t, x), np.interp(t_new, t, y)]), t_new


def trajectory_position(xy: np.ndarray, t: np.ndarray, tau: float):
    """在按时间均匀参数化的轨道上取 tau 时刻的位置；粒子已离开画面时返回 None。"""
    if len(t) == 0 or tau < 0.0 or tau > t[-1]:
        return None
    return np.array([np.interp(tau, t, xy[:, 0]), np.interp(tau, t, xy[:, 1]), 0.0])


# ───────────────────────────── Morse 势能与 H2 电子云 ─────────────────────────────
def morse_potential(R, De: float = H2_MORSE["De"], a: float = H2_MORSE["a"], Re: float = H2_MORSE["Re"]):
    """Morse 势能曲线 V(R) = De (1 - e^{-a(R-Re)})^2 - De（R 单位 Å，V 单位 eV）。"""
    R = np.asarray(R, dtype=float)
    return De * (1.0 - np.exp(-a * (R - Re))) ** 2 - De


def h2_orbital(X, Y, R: float, sign: int = 1, zeta: float = H2_ZETA, z: float = 0.0) -> np.ndarray:
    """H2 的 LCAO 分子轨道 psi_+- = N (e^{-zeta r_A} ± e^{-zeta r_B})，核间距 R（Å）。"""
    X = np.asarray(X, dtype=float)
    Y = np.asarray(Y, dtype=float)
    r_a = np.sqrt((X + R / 2.0) ** 2 + Y**2 + z**2)
    r_b = np.sqrt((X - R / 2.0) ** 2 + Y**2 + z**2)
    norm = np.sqrt(zeta**3 / np.pi)
    return norm * (np.exp(-zeta * r_a) + sign * np.exp(-zeta * r_b))


def h2_density(X, Y, R: float, sign: int = 1, **kwargs) -> np.ndarray:
    """|psi_+-|^2：sign=+1 成键（相长叠加），sign=-1 反键（相消，核间节面）。"""
    return h2_orbital(X, Y, R, sign=sign, **kwargs) ** 2


def h2_atomic_density(X, Y, R: float, zeta: float = H2_ZETA, z: float = 0.0) -> np.ndarray:
    """两个未相互作用氢 1s 原子轨道的密度之和（核间距 R 很大时的极限）。"""
    X = np.asarray(X, dtype=float)
    Y = np.asarray(Y, dtype=float)
    r_a = np.sqrt((X + R / 2.0) ** 2 + Y**2 + z**2)
    r_b = np.sqrt((X - R / 2.0) ** 2 + Y**2 + z**2)
    norm = np.sqrt(zeta**3 / np.pi)
    return (norm * np.exp(-zeta * r_a)) ** 2 + (norm * np.exp(-zeta * r_b)) ** 2


# ───────────────────────────── 德布罗意驻波 ─────────────────────────────
def standing_wave_ring(
    radius: float,
    waves: float,
    amplitude: float = 0.16,
    n_points: int = 720,
    phase: float = 0.0,
    closed: bool = True,
) -> np.ndarray:
    """圆轨道上的德布罗意驻波：r(theta) = radius + amplitude * sin(waves * theta + phase)。

    waves 为整数时首尾相接（2 pi r = n lambda 成立，共振驻波）；
    非整数时曲线无法闭合（相消干涉）。返回 (N,3) 点列。
    """
    theta = np.linspace(0.0, 2.0 * np.pi, n_points, endpoint=not closed)
    r = radius + amplitude * np.sin(waves * theta + phase)
    return np.column_stack([r * np.cos(theta), r * np.sin(theta), np.zeros_like(theta)])


def self_check() -> dict:
    """数值自检：返回关键物理量的校验结果（供开发期核对）。"""
    r = np.linspace(0.0, 80.0, 400001)
    out = {}
    for n, l in ((1, 0), (2, 0), (2, 1), (3, 2)):
        P = radial_probability(n, l, r)
        out[f"norm_{n}{'spdf'[l]}"] = float(np.trapezoid(P, r))
    out["bohr_1s_energy_eV"] = float(bohr_energy(1))
    out["balmer_nm"] = [round(line["wavelength_nm"], 2) for line in balmer_lines()]
    out["scatter_deg"] = {
        f"b={b}": round(float(np.degrees(coulomb_scattering_angle(b, 1.0))), 2)
        for b in (0.05, 0.5, 1.0, 3.0)
    }
    out["morse_min_eV"] = float(morse_potential(H2_MORSE["Re"]))
    out["morse_inf_eV"] = float(morse_potential(50.0))
    return out
