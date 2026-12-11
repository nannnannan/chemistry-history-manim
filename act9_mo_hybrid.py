# -*- coding: utf-8 -*-
"""
act9_mo_hybrid.py — Act 9 · 共价键理论（后两讲）

  9A MolecularOrbital [2D Scene]  1927 · 分子轨道理论
      LCAO（原子轨道线性组合）→ 成键 σ / 反键 σ*（真实二维密度场）
      → 原子轨道—分子轨道相关能级图与电子填充
      → 键级 =（成键电子数 − 反键电子数）/ 2
      → H2（键级 1）/ He2（键级 0，不存在）/ O2（键级 2，2 个未成对电子 → 顺磁性）
      → 收尾：苯的离域 π 电子云（分子轨道不再是"局域在两个原子之间"）

  9B Hybridization    [2D Scene]  1931 · 杂化轨道
      s 与 p 轨道的线性组合 → sp（180°）/ sp2（120°）/ sp3（109.5°）
      轨道瓣形状全部由 numpy 解析计算（Slater 型 1s / 2p 线性组合 + 拒绝采样）
      → BeCl2（直线）/ BF3（平面三角）/ CH4（正四面体）

物理与计算来源
  * 成键 / 反键电子密度：physics.h2_density(sign=+1 / -1)（H2 的 LCAO，R 单位 Å）
  * 两个未相互作用 1s 的极限：physics.h2_atomic_density
  * 氢原子 1s / 2p 概率点云：physics.sample_orbital(n, l, m, seed=42)
  * 杂化轨道：psi = (1/sqrt(n))·s + sqrt((n−1)/n)·p_u
    s 与 p 取同指数 Slater 型（zeta），角度部分精确、径向包络取 1s；
    节点球面满足 u·r = −1/(zeta·sqrt(n−1))（sp 为大小叶 + 背面小叶的经典图像）。
  * 苯的 π 电子密度：6 环 Hückel 紧束缚（邻接矩阵本征矢）+ 高斯展宽的局域 p 轨道。
  * 所有随机数一律 np.random.default_rng(42)。

Soundtrack Cue（配乐情绪与节拍建议）
  器乐音色
    · 底色：低频合成器持续音（无旋律，像能量本底）+ 玻璃质键盘单音（每次能级填充一个音）
    · 成键段：加入温暖弦乐群（viola / cello），相长叠加处叠一层上行琶音
    · 反键段：撤掉弦乐，只留一条低频不谐和音与极轻的金属摩擦噪声
    · 键级段落：每敲定一个键级数字，落一个干净的木质定音鼓（pulsar）
    · 杂化段：改用钟琴（celesta）+ 竖琴的三音循环，暗示 sp / sp2 / sp3 的等分几何
  情绪弧线
    9A：①「两团孤立的雾」原子轨道 → ②「相长」暖光合并（成键）→ ③「相消」中缝裂开（反键）
         → ④「记账」能级图上逐个电子落位 → ⑤「判生死」He2 键级 0 被划掉、O2 顺磁性亮起
         → ⑥「升维」电子从两个核之间散开成一张环绕的环（离域）
    9B：①「两片叶」s 与 p 并置 → ②「捏合」sp 的两瓣反向拉直 → ③「三角」sp2 的 120° 展开
         → ④「四面」sp3 的 109.5° 立体收拢 → ⑤「定格」三栏并列，sp3 亮起
  节拍建议
    · 低频脉冲与"电子落位"同步，每落一个电子约 0.5 秒一次；
    · 成键相长叠加的瞬间给一记暖弦乐和弦；反键节面出现的瞬间撤掉高频；
    · 三个分子的键级数字（1 / 0 / 2）各落一记定音鼓，He2 的 0 落在低音区并加一次闷响；
    · O2 两个未成对电子亮起时加一声轻微的金属"叮"，随后是持续低频（顺磁性的暗示）；
    · 杂化段的钟琴三音循环按 sp / sp2 / sp3 各上一次，末拍停在 109.5° 上。
  卡点（9A 实测时间轴 27.3 s）：
    00:00.0 标牌浮现（成键和弦前的静场）
    00:00.8 两团孤立原子轨道雾出现（核间距 2.60 Å）
    00:02.0 LCAO 铭文浮现
    00:03.8 两原子靠近 + 相长叠加 → 成键 σ（暖弦乐和弦落点，00:05.4 静默凝视）
    00:07.2 相消叠加 → 反键 σ* 与核间节面（撤掉高频，00:08.6 静默凝视）
    00:10.4 分子视图退场，键级铭文接管
    00:11.6 能级图铺开、低频脉冲开始
    00:14.1 H2 电子落位、键级 1（第一记定音鼓）
    00:16.2 He2 反键填满、键级 0（低音闷响）
    00:18.3 2s / 2p 能级与相关线登场
    00:20.1 O2 π* 两个未成对电子亮起（金属"叮"）
    00:22.5 能级图退场
    00:23.3 苯的离域 π 环铺开（00:24.4 静默凝视）
    00:26.2 落黑，27.3 结束
  卡点（9B 实测时间轴 23.6 s）：
    00:00.8 1s 与 2p_z 两团真实概率点云并置
    00:02.1 母轨道标签与杂化通式浮现
    00:05.1 母轨道退场，三栏杂化轨道同时成形（钟琴三音）
    00:08.2 键角弧线绘制
    00:09.5 180° / 120° / 109.5° 逐一浮现
    00:12.7 分子式 BeCl2 / BF3 / CH4 落位
    00:15.8 sp3 栏亮起、sp3 键角铭文浮现
    00:19.5 终帧凝视（00:22.5 落黑）
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Create,
    DashedVMobject,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    MathTex,
    RIGHT,
    ReplacementTransform,
    Scene,
    UP,
    VGroup,
    VMobject,
    ValueTracker,
)

import physics
import vfx
from common import (
    EASE,
    FORMULA_COLOR,
    TEXT_MAIN,
    DensityField,
    apply_era,
    build_hud,
    chem,
    close_to_black,
    cue,
    en_text,
    fade_to_invisible,
    fit_cloud,
    inscription,
    make_glow_cloud,
    make_glow_dot,
    make_soft_blob,
    make_stardust,
    mix_colors,
    open_from_black,
    q,
    safe_report,
)

BG = "#04060D"
ACCENT = "#38E8FF"        # 量子电光青（成键 / 杂化轨道）
MAGENTA = "#FF4D8D"       # 负相位品红（反键）
GOLD = "#FFD166"           # 光子金（电子 / 键角 / 离域）
VIOLET = "#7C6CFF"        # 深空紫
STEEL = "#4E627A"
DIM = "#8FA3B8"

# ═════════════════ 9A · 分子轨道理论 版面常量 ═════════════════
MO_FIELD_X = (-2.80, 2.80)      # 二维密度场（场景单位）
MO_FIELD_Y = (-1.60, 1.90)
MO_NUC_Y = 0.15                # 核连线高度
MO_ANG = 1.0                   # 场景单位 / 埃
MO_R = 1.24                    # 成键时的核间距（Å）
MO_R_START = 2.60              # 起始核间距（Å）：两个原子先分开
MO_ZETA_ATOM = 1.89            # 孤立氢 1s 的 Slater 指数（1/a0，Å⁻¹）
MO_LABEL_Y = -2.05             # 轨道符号标签高度

MO_AXIS_X = -5.20              # 能量轴
MO_AO_X = -3.20                # 原子轨道列
MO_MO_X = 0.40                 # 分子轨道列
MO_LEVEL_W = 1.60              # 能级线长度
MO_READOUT_X = 4.40            # 右侧读数栏

MO_AO_1S_Y = 1.65
MO_AO_2S_Y = 0.15
MO_AO_2P_Y = -1.80

# (键, 高度, 类型, 符号, 简并度)
MO_LEVELS = [
    ("s1*",   2.00, "anti", r"\sigma^{*}_{1s}", 1),
    ("s1",    1.30, "bond", r"\sigma_{1s}",   1),
    ("s2*",   0.50, "anti", r"\sigma^{*}_{2s}", 1),
    ("s2",   -0.20, "bond", r"\sigma_{2s}",   1),
    ("p2",   -1.05, "bond", r"\sigma_{2p_z}", 1),
    ("pi2",  -1.60, "bond", r"\pi_{2p}",      2),
    ("pi2*", -2.15, "anti", r"\pi^{*}_{2p}",   2),
]
MO_LEVEL_Y = {k: y for k, y, _, _, _ in MO_LEVELS}
MO_LEVEL_KIND = {k: kind for k, _, kind, _, _ in MO_LEVELS}
MO_LEVEL_DEG = {k: d for k, _, _, _, d in MO_LEVELS}

MO_OCC_H2 = {"s1": [2]}
MO_OCC_HE2 = {"s1": [2], "s1*": [2]}
MO_OCC_O2 = {
    "s1": [2],
    "s1*": [2],
    "s2": [2],
    "s2*": [2],
    "p2": [2],
    "pi2": [2, 2],
    "pi2*": [1, 1],
}

# ═════════════════ 9B · 杂化轨道 版面常量 ═════════════════
HYB_COL_X = (-4.30, 0.0, 4.30)
HYB_DIAG_Y = 0.50              # 分子图（中心原子）高度
HYB_SYM_Y = 2.20               # sp / sp2 / sp3 符号高度
HYB_FORM_Y = -1.45             # 分子式高度
HYB_BOND = 1.04                # 键长（场景单位）
HYB_CLOUD_R = 0.92             # 杂化轨道点云拟合半径
HYB_ZETA = 1.75                # Slater 指数
HYB_ARC_R = 0.40               # 键角弧线半径
HYB_LABEL_R = 0.74             # 键角标签半径（sp3 另用更深半径）

# sp3：两条在画面平面内（张角恰为 109.47°），两条垂直于画面（一前一后）
TET_DIRS = np.array(
    [
        [0.8164965809, 0.5773502692, 0.0],
        [-0.8164965809, 0.5773502692, 0.0],
        [0.0, -0.5773502692, 0.8164965809],
        [0.0, -0.5773502692, -0.8164965809],
    ]
)


# ─────────────────── V3：右上角历史锚点 / 金句窄条 ───────────────────
#  V3 时间轴已移到底栏，右上角 y∈[2.50, 2.95] 空出来；
#  把 vfx.history_card / quote_card 的纵向大卡压扁成横向窄条（宽 ≤ 3.2、高 ≤ 0.42），
#  贴在顶部横带里，既不压 MO 右侧读数栏（x=4.40, y∈[-0.2,0.9]），
#  也不压 HYB 的 sp³ 栏符号（x=4.30, y≈2.20）。
def history_strip(
    year: str,
    name_zh: str,
    name_en: str,
    life: str,
    place_zh: str,
    era: str = "III",
    max_w: float = 3.2,
    max_h: float = 0.30,
    right: float = 6.55,
    y: float = 2.68,
) -> VGroup:
    """历史锚点横向窄条：巨大年份 + 姓名 + 生卒 + 地点，压成一行贴右上角。"""
    card = vfx.history_card(year, name_zh, name_en, life, place_zh, era=era)
    strip = VGroup(card[0], card[2], card[3]).arrange(RIGHT, buff=0.26, aligned_edge=DOWN)
    s = min(max_h / max(strip.height, 1e-6), max_w / max(strip.width, 1e-6))
    strip.scale(s)
    strip.move_to([right, y, 0.0], aligned_edge=RIGHT)
    strip.set_z_index(35)
    return strip


def quote_strip(
    zh: str,
    en: str = "",
    color: str = TEXT_MAIN,
    max_w: float = 3.2,
    max_h: float = 0.42,
    right: float = 2.30,
    y: float = 2.70,
) -> VGroup:
    """金句卡：压扁后贴在顶部横带（与历史条左右错开）。"""
    card = vfx.quote_card(zh, en, color=color)
    s = min(max_h / max(card.height, 1e-6), max_w / max(card.width, 1e-6))
    card.scale(s)
    card.move_to([right, y, 0.0], aligned_edge=RIGHT)
    card.set_z_index(35)
    return card


# ═══════════════════════ 通用数值工具 ═══════════════════════
def hybrid_psi(xyz, u, n_hybrid: int, zeta: float) -> np.ndarray:
    """杂化轨道波函数 psi = (1/sqrt(n))·s + sqrt((n−1)/n)·p_u（Slater 型，同指数）。

    s = (zeta^3/pi)^{1/2} e^{−zeta r}，p_u = (zeta^5/pi)^{1/2} (u·r) e^{−zeta r}。
    二维切片与三维取样给出同一形状（p/s 之比恒为 zeta·(u·r)）。
    """
    xyz = np.asarray(xyz, dtype=float)
    u = np.asarray(u, dtype=float)
    r = np.linalg.norm(xyz, axis=-1)
    exp = np.exp(-zeta * r)
    s = (zeta ** 3 / math.pi) ** 0.5 * exp
    p = (zeta ** 5 / math.pi) ** 0.5 * np.einsum("...i,i->...", xyz, u) * exp
    return s / math.sqrt(n_hybrid) + p * math.sqrt((n_hybrid - 1.0) / n_hybrid)


def sample_hybrid(u, n_hybrid: int, zeta: float, n_points: int, dims: int = 2,
                  half: float = 2.45, seed: int = 42):
    """拒绝采样 |psi|^2（固定种子 default_rng(42)），返回 (点集 (N,3), 密度 (N,))。"""
    rng = np.random.default_rng(seed)
    grid = np.linspace(-half, half, 81)
    if dims == 2:
        gx, gy = np.meshgrid(grid, grid)
        probe = np.column_stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)])
    else:
        gx, gy, gz = np.meshgrid(grid, grid, grid, indexing="ij")
        probe = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
    pmax = float((hybrid_psi(probe, u, n_hybrid, zeta) ** 2).max()) * 1.05

    kept = []
    total = 0
    while total < n_points:
        batch = max(8000, 3 * n_points)
        if dims == 2:
            cand = rng.uniform(-half, half, size=(batch, 2))
            cand3 = np.column_stack([cand, np.zeros(batch)])
        else:
            cand3 = rng.uniform(-half, half, size=(batch, 3))
        prob = hybrid_psi(cand3, u, n_hybrid, zeta) ** 2 / pmax
        mask = rng.uniform(0.0, 1.0, size=batch) < prob
        kept.append(cand3[mask])
        total += int(mask.sum())
    pts = np.vstack(kept)[:n_points]
    dens = hybrid_psi(pts, u, n_hybrid, zeta) ** 2
    return pts, dens


def project_dir(u: np.ndarray, beta_deg: float) -> tuple:
    """把三维方向投影到画面（绕画面竖直轴倾斜 beta 度观察），返回 (屏幕方向, 深度)。"""
    b = math.radians(beta_deg)
    e1 = np.array([math.cos(b), 0.0, -math.sin(b)])
    e2 = np.array([0.0, 1.0, 0.0])
    nhat = np.array([math.sin(b), 0.0, math.cos(b)])
    return np.array([float(u @ e1), float(u @ e2)]), float(u @ nhat)


def arc_between(p1, p2, radius: float, color: str, width: float = 2.2,
                 span_deg: float | None = None):
    """两点之间的圆弧。返回 (VMobject, 中点角度)。

    span_deg=None 时取劣弧（恰好 180° 时固定走上半平面）；
    指定 span_deg 时以两方向的角平分线为轴画出该张角 —— sp3 的投影会轻微压缩
    画面夹角，用真实四面体角 109.47° 画弧，端点仍落在键线上。
    """
    a1 = math.atan2(p1[1], p1[0])
    a2 = math.atan2(p2[1], p2[0])
    if span_deg is None:
        delta = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        if abs(abs(delta) - math.pi) < 1e-6:
            delta = math.pi
        mid = a1 + delta / 2.0
    else:
        bis = p1 / max(float(np.linalg.norm(p1)), 1e-9) + p2 / max(
            float(np.linalg.norm(p2)), 1e-9
        )
        mid = math.atan2(bis[1], bis[0])
        delta = math.radians(span_deg)
    pts = np.array(
        [
            [
                radius * math.cos(mid - delta / 2 + t * delta),
                radius * math.sin(mid - delta / 2 + t * delta),
                0.0,
            ]
            for t in np.linspace(0.0, 1.0, 56)
        ]
    )
    vm = VMobject(color=color, stroke_width=width)
    vm.set_points_smoothly(pts)
    return vm, mid


def huckel_benzene_pi(n_points: int = 560, seed: int = 42):
    """苯的离域 π 电子云：Hückel 紧束缚 + 高斯展宽的局域 p 轨道。

    H = A（6 环邻接矩阵），本征值 2 / 1(简并) / −1(简并) / −2；
    6 个 π 电子占据最低的 1 + 2 条轨道。把局域 p 轨道按高斯展宽后，
    连续环向密度 rho(phi) = 2·sum_occ |sum_j c_kj g(phi − phi_j)|^2。
    返回 (环上采样点 (N,3), 亮度系数 (N,), 环角 (N,))。
    """
    n_sites = 6
    adj = np.zeros((n_sites, n_sites))
    for i in range(n_sites):
        adj[i, (i + 1) % n_sites] = 1.0
        adj[i, (i - 1) % n_sites] = 1.0
    w, v = np.linalg.eigh(adj)
    order = np.argsort(w)
    v = v[:, order]
    n_occ = 3                                  # 6 个 π 电子 → 3 条占据轨道

    phi_c = np.arange(n_sites) * (2 * math.pi / n_sites)
    m = 720
    phi = np.linspace(0.0, 2 * math.pi, m, endpoint=False)
    sigma = 0.40
    rho = np.zeros(m)
    for k in range(n_occ):
        coef = v[:, k]
        psi = np.zeros(m, dtype=complex)
        for j in range(n_sites):
            d = np.angle(np.exp(1j * (phi - phi_c[j])))
            psi += coef[j] * np.exp(-0.5 * (d / sigma) ** 2)
        rho += 2.0 * np.abs(psi) ** 2
    rho = rho / max(rho.max(), 1e-9)

    # 沿正六边形周长采样 π 电子云（面内投影 = 碳骨架外缘的电子晕）
    rng = np.random.default_rng(seed)
    ring_r = 1.42
    verts = np.array(
        [
            [ring_r * math.cos(math.pi / 2 + j * math.pi / 3),
             ring_r * math.sin(math.pi / 2 + j * math.pi / 3)]
            for j in range(n_sites)
        ]
    )
    t = rng.uniform(0.0, 1.0, n_points)
    seg = np.clip((t * n_sites).astype(int), 0, n_sites - 1)
    frac = t * n_sites - seg
    pts2 = verts[seg] * (1.0 - frac)[:, None] + verts[(seg + 1) % n_sites] * frac[:, None]
    jitter = rng.normal(0.0, 0.055, size=(n_points, 2))
    pts2 = pts2 + jitter
    ang = np.arctan2(pts2[:, 1], pts2[:, 0]) % (2 * math.pi)
    idx = np.clip(((ang / (2 * math.pi)) * m).astype(int), 0, m - 1)
    bright = 0.28 + 0.72 * rho[idx]
    pts3 = np.column_stack([pts2[:, 0], pts2[:, 1], np.zeros(n_points)])
    return pts3, bright, ang


# ═══════════════════════ 9A · 分子轨道理论 ═══════════════════════
class MolecularOrbital(Scene):
    """1927 · 分子轨道理论：LCAO → 成键/反键 → 能级图 → 键级 → 离域。"""

    def construct(self) -> None:
        apply_era(self, "III")
        plaque, bar = build_hud(
            11,
            "1927 · 分子轨道理论",
            "Molecular Orbital Theory",
            "III",
        )
        stardust = make_stardust(n=q(70, 160), seed=7, bg=BG)
        self.add(stardust)
        self.plaque, self.bar = plaque, bar   # 供 zoom_through 排除 HUD

        open_from_black(
            self,
            FadeIn(plaque, shift=DOWN * 0.12),
            FadeIn(bar),
            FadeIn(stardust),
            run_time=0.8,
        )

        self.mo_t = ValueTracker(0.0)
        self.mo_R = ValueTracker(MO_R_START)
        self._molecular_view()
        self._energy_diagram()
        self._examples()
        self._delocalization()

        print("SAFE 9A:", safe_report(
            plaque, bar, self.ins_bo, self.readout_o2, self.mo_lines, self.axis_group
        ))

        self.field.clear_updaters()
        # V3：FadeOut 会在 clean_up_from_scene 把样式复原（可能瞬间"弹回"），
        #      改用 fade_to_invisible（只作用于仍在场的对象）+ 兜底 remove，杜绝重影。
        close_to_black(
            self,
            FadeOut(stardust),        # 星尘是 PMobject：只有 FadeOut 能改写逐点 rgba
            *fade_to_invisible(plaque, bar, self.benzene, self.benzene_label),
            run_time=0.9,
        )
        self.remove(plaque, bar, stardust, self.benzene, self.benzene_label)

    # ───────── 相 1：LCAO 叠加（真实密度场） ─────────
    def _molecular_view(self) -> None:
        def density_fn(X, Y):
            t = float(self.mo_t.get_value())
            R = float(self.mo_R.get_value())
            atomic = physics.h2_atomic_density(X, Y, R, zeta=MO_ZETA_ATOM)
            bonding = physics.h2_density(X, Y, R, sign=1)
            anti = physics.h2_density(X, Y, R, sign=-1)
            if t <= 1.0:
                return (1.0 - t) * atomic + t * bonding
            w = t - 1.0
            return (1.0 - w) * bonding + w * anti

        self.field = DensityField(
            density_fn,
            x_range=MO_FIELD_X,
            y_range=MO_FIELD_Y,
            grid_w=q(180, 340),
            grid_h=q(160, 300),
            color=ACCENT,
            gamma=0.55,
            edge_fade=0.22,
        )
        self.field.add_updater(lambda m: m.refresh())

        dx = 0.5 * MO_R_START * MO_ANG
        self.nuclei = VGroup(
            make_glow_dot([-dx, MO_NUC_Y, 0.0], radius=0.075, color=GOLD),
            make_glow_dot([dx, MO_NUC_Y, 0.0], radius=0.075, color=GOLD),
        )

        def nuclei_updater(m, dt):
            half = 0.5 * float(self.mo_R.get_value()) * MO_ANG
            m[0].move_to([-half, MO_NUC_Y, 0.0])
            m[1].move_to([half, MO_NUC_Y, 0.0])

        self.nuclei.add_updater(nuclei_updater)
        self.node = DashedVMobject(
            Line([0.0, MO_NUC_Y - 1.40, 0.0], [0.0, MO_NUC_Y + 1.40, 0.0]),
            num_dashes=26,
            color=MAGENTA,
            stroke_width=1.8,
        ).set_opacity(0.0)

        self.lab_atomic = self._state_label(r"1s_A + 1s_B", "atomic orbitals", DIM)
        self.lab_bond = self._state_label(r"\sigma_{1s}", "bonding", ACCENT)
        self.lab_anti = self._state_label(r"\sigma^{*}_{1s}", "antibonding", MAGENTA)

        self.ins_lcao = inscription(
            r"\psi_{\mathrm{MO}} = c_A\psi_A \pm c_B\psi_B", font_size=28
        )

        self.play(FadeIn(self.field), FadeIn(self.nuclei), run_time=1.2, rate_func=EASE)
        self.play(FadeIn(self.lab_atomic), FadeIn(self.ins_lcao), run_time=0.7)
        self.wait(1.1)

        # 两个原子靠近 + 相长叠加 → 成键
        self.play(
            self.mo_t.animate.set_value(1.0),
            self.mo_R.animate.set_value(MO_R),
            FadeOut(self.lab_atomic),
            FadeIn(self.lab_bond),
            run_time=1.6,
            rate_func=EASE,
        )
        self.wait(1.6)

        # 相消叠加 → 反键（核间出现节面）
        self.play(
            self.mo_t.animate.set_value(2.0),
            FadeOut(self.lab_bond),
            FadeIn(self.lab_anti),
            self.node.animate.set_opacity(0.9),
            run_time=1.4,
            rate_func=EASE,
        )
        self.wait(1.6)

    def _state_label(self, tex: str, word: str, color: str) -> VGroup:
        sym = MathTex(tex, font_size=28, color=color)
        txt = en_text(word, font_size=15, color=DIM)
        group = VGroup(sym, txt).arrange(DOWN, buff=0.14)
        group.move_to([0.0, MO_LABEL_Y, 0.0])
        return group

    # ───────── 相 2：相关能级图 ─────────
    def _energy_diagram(self) -> None:
        self.ins_bo = inscription(r"\text{Bond order} = \dfrac{N_b - N_a}{2}")

        # 清场：分子视图退场（与键级铭文同拍，不留空场）
        self.field.clear_updaters()
        self.nuclei.clear_updaters()
        self.play(
            FadeOut(self.field),
            FadeOut(self.nuclei),
            FadeOut(self.node),
            FadeOut(self.lab_anti),
            FadeOut(self.ins_lcao),
            FadeIn(self.ins_bo),
            run_time=1.2,
            rate_func=EASE,
        )
        self.remove(self.field, self.nuclei, self.node, self.lab_anti, self.ins_lcao)

        # 能量轴
        axis = Line(
            [MO_AXIS_X, -2.40, 0.0], [MO_AXIS_X, 2.22, 0.0],
            stroke_width=1.2, color=STEEL,
        ).set_opacity(0.8)
        axis_tip = Arrow(
            [MO_AXIS_X, 2.22, 0.0], [MO_AXIS_X, 2.44, 0.0],
            buff=0, stroke_width=1.2, color=STEEL,
            max_tip_length_to_length_ratio=0.5,
            max_stroke_width_to_length_ratio=12,
        )
        e_label = MathTex("E", font_size=20, color=DIM)
        e_label.move_to([MO_AXIS_X - 0.30, 2.18, 0.0])
        self.axis_group = VGroup(axis, axis_tip, e_label)

        # 原子轨道列：1s 先登场，2s / 2p 留到 O2 段
        self.ao_1s = VGroup()
        self.ao_2sp = VGroup()
        for y, tex, target in (
            (MO_AO_1S_Y, r"1s", self.ao_1s),
            (MO_AO_2S_Y, r"2s", self.ao_2sp),
            (MO_AO_2P_Y, r"2p", self.ao_2sp),
        ):
            target.add(
                Line(
                    [MO_AO_X - MO_LEVEL_W / 2, y, 0.0],
                    [MO_AO_X + MO_LEVEL_W / 2, y, 0.0],
                    stroke_width=2.2, color=DIM,
                )
            )
            lab = MathTex(tex, font_size=16, color=DIM)
            lab.move_to([MO_AO_X - MO_LEVEL_W / 2 - 0.34, y, 0.0])
            target.add(lab)
        self.ao_group = VGroup(self.ao_1s, self.ao_2sp)

        # 相关线（原子轨道 → 分子轨道）
        def corr(y_ao, y_mo, opacity=0.32):
            return DashedVMobject(
                Line(
                    [MO_AO_X + MO_LEVEL_W / 2, y_ao, 0.0],
                    [MO_MO_X - MO_LEVEL_W / 2, y_mo, 0.0],
                ),
                num_dashes=18,
                color=STEEL,
                stroke_width=1.1,
            ).set_opacity(opacity)

        self.corr_1s = VGroup(corr(MO_AO_1S_Y, MO_LEVEL_Y["s1"]),
                               corr(MO_AO_1S_Y, MO_LEVEL_Y["s1*"]))
        self.corr_2p = VGroup(
            corr(MO_AO_2S_Y, MO_LEVEL_Y["s2"], 0.26),
            corr(MO_AO_2S_Y, MO_LEVEL_Y["s2*"], 0.26),
            corr(MO_AO_2P_Y, MO_LEVEL_Y["p2"], 0.26),
            corr(MO_AO_2P_Y, MO_LEVEL_Y["pi2"], 0.20),
            corr(MO_AO_2P_Y, MO_LEVEL_Y["pi2*"], 0.26),
        )
        self.corr_group = VGroup(self.corr_1s, self.corr_2p)

        # 分子轨道能级
        self.mo_lines = VGroup()
        self.mo_labels = VGroup()
        self.level_lines = {}
        self.level_labels = {}
        for key, y, kind, tex, deg in MO_LEVELS:
            color = ACCENT if kind == "bond" else MAGENTA
            lines = VGroup()
            if deg == 1:
                lines.add(
                    Line(
                        [MO_MO_X - MO_LEVEL_W / 2, y, 0.0],
                        [MO_MO_X + MO_LEVEL_W / 2, y, 0.0],
                        stroke_width=2.6, color=color,
                    )
                )
            else:
                lines.add(
                    Line(
                        [MO_MO_X - MO_LEVEL_W / 2, y, 0.0],
                        [MO_MO_X - 0.06, y, 0.0],
                        stroke_width=2.6, color=color,
                    )
                )
                lines.add(
                    Line(
                        [MO_MO_X + 0.06, y, 0.0],
                        [MO_MO_X + MO_LEVEL_W / 2, y, 0.0],
                        stroke_width=2.6, color=color,
                    )
                )
            lab = MathTex(tex, font_size=17, color=GOLD if key == "pi2*" else color)
            lab.move_to([MO_MO_X + 1.60, y + 0.01, 0.0])
            self.level_lines[key] = lines
            self.level_labels[key] = lab
            self.mo_lines.add(lines)
            self.mo_labels.add(lab)

        self.arrows_h2 = self._arrows(MO_OCC_H2)
        self.arrows_he2 = self._arrows(MO_OCC_HE2)
        self.arrows_o2 = self._arrows(MO_OCC_O2)

        # V3：键级以可滚动计数器呈现（H₂ 0→1，He₂ 1→0，O₂ 0→2）
        self.readout_h2, self.note_h2 = self._readout(r"\ce{H2}", 1, None, DIM, start=0)
        self.readout_he2, self.note_he2 = self._readout(
            r"\ce{He2}", 0, "does not exist", MAGENTA, start=1
        )
        self.readout_o2, self.note_o2 = self._readout(
            r"\ce{O2}", 2, "paramagnetic", GOLD, start=0
        )

        # 分阶段登场
        self.play(Create(self.axis_group), FadeIn(self.ao_1s), run_time=0.9)
        self.play(Create(self.corr_1s), run_time=0.7)
        self.play(
            Create(self.level_lines["s1"]),
            Create(self.level_lines["s1*"]),
            FadeIn(self.level_labels["s1"]),
            FadeIn(self.level_labels["s1*"]),
            run_time=0.9,
        )
        self.play(FadeIn(self.arrows_h2), FadeIn(self.readout_h2), run_time=0.8)
        # V3：H₂ 键级数值滚动 0 -> 1
        self.play(
            vfx.roll_counter(
                self.readout_h2.bo_counter, 0, 1, run_time=0.9, scene=self, sound="tick"
            ),
            run_time=0.9,
        )
        self.wait(0.4)

    def _arrows(self, occ: dict) -> VGroup:
        """在能级线上画电子箭头：成对为 ↑↓（白），未成对为单箭头（金）。"""
        group = VGroup()
        for key, counts in occ.items():
            y = MO_LEVEL_Y[key]
            deg = MO_LEVEL_DEG[key]
            for i, count in enumerate(counts):
                if count <= 0:
                    continue
                x = MO_MO_X if deg == 1 else MO_MO_X - 0.43 + 0.86 * i
                color = TEXT_MAIN if count == 2 else GOLD
                if count == 2:
                    up = Arrow(
                        [x - 0.07, y + 0.02, 0.0], [x - 0.07, y + 0.30, 0.0],
                        buff=0, stroke_width=3.0, color=color,
                        max_tip_length_to_length_ratio=0.45,
                        max_stroke_width_to_length_ratio=12,
                    )
                    down = Arrow(
                        [x + 0.07, y + 0.02, 0.0], [x + 0.07, y - 0.24, 0.0],
                        buff=0, stroke_width=3.0, color=color,
                        max_tip_length_to_length_ratio=0.45,
                        max_stroke_width_to_length_ratio=12,
                    )
                    group.add(up, down)
                else:
                    up = Arrow(
                        [x, y + 0.02, 0.0], [x, y + 0.30, 0.0],
                        buff=0, stroke_width=3.0, color=color,
                        max_tip_length_to_length_ratio=0.45,
                        max_stroke_width_to_length_ratio=12,
                    )
                    group.add(up)
        return group

    def _readout(self, mol_tex: str, bond_order: int, note, note_color: str,
                 start: float | None = None):
        """右侧读数栏：返回 (主组：分子式 + 键级, 备注文字或 None)。

        主组用 ReplacementTransform 在三个分子之间做形变过渡（不会重影）；
        备注单独存在、先退后进，避免两行文字叠在一起。
        V3：键级数字改成 DecimalNumber 计数器（start → bond_order 之间可滚动）。
        """
        mol = chem(mol_tex, font_size=34)
        cnt = vfx.make_counter(
            float(bond_order if start is None else start),
            decimals=0,
            font_size=26,
            color=FORMULA_COLOR,
        )
        bo = VGroup(
            MathTex(r"\text{bond order} =", font_size=26, color=FORMULA_COLOR),
            cnt,
        ).arrange(RIGHT, buff=0.08)
        group = VGroup(mol, bo).arrange(DOWN, buff=0.30)
        group.move_to([MO_READOUT_X, 0.35, 0.0])
        note_mob = None
        if note:
            note_mob = en_text(note, font_size=15, color=note_color)
            note_mob.move_to([MO_READOUT_X, -0.75, 0.0])
        group.bo_counter = cnt          # 供 vfx.roll_counter 使用
        return group, note_mob

    # ───────── 相 2 续：三个分子的键级 ─────────
    def _examples(self) -> None:
        # He2：反键轨道被填满 → 键级 0
        # V3：冲突印章「不存在 / DOES NOT EXIST」砸在读数栏上方（朱红 = 冲突）
        stamp = vfx.make_stamp("不存在", "DOES NOT EXIST", color=vfx.STAMP_RED)
        stamp.move_to([MO_READOUT_X, 1.62, 0.0])
        self.add(stamp)
        self.play(
            FadeOut(self.arrows_h2),
            FadeIn(self.arrows_he2),
            ReplacementTransform(self.readout_h2, self.readout_he2),
            FadeIn(self.note_he2),
            vfx.stamp_slam(self, stamp, run_time=0.9),
            run_time=0.9,
        )
        # V3：He₂ 键级数值滚动 1 -> 0
        self.play(
            vfx.roll_counter(
                self.readout_he2.bo_counter, 1, 0, run_time=0.9, scene=self, sound="tick"
            ),
            run_time=0.9,
        )
        self.wait(0.3)

        # O2：2s / 2p 能级与相关线登场
        self.play(
            Create(self.level_lines["s2"]),
            Create(self.level_lines["s2*"]),
            Create(self.level_lines["p2"]),
            Create(self.level_lines["pi2"]),
            Create(self.level_lines["pi2*"]),
            FadeIn(self.level_labels["s2"]),
            FadeIn(self.level_labels["s2*"]),
            FadeIn(self.level_labels["p2"]),
            FadeIn(self.level_labels["pi2"]),
            FadeIn(self.level_labels["pi2*"]),
            FadeIn(self.ao_2sp),
            run_time=1.0,
            rate_func=EASE,
        )
        self.play(Create(self.corr_2p), run_time=0.8)
        # 印章退场（He₂ 段落结束）+ 备注淡出
        self.play(FadeOut(self.note_he2), FadeOut(stamp), run_time=0.35)
        # V3：π*₂p 两个未成对电子 → 画中画放大镜 + 脉冲波纹
        self.lens = vfx.make_lens(
            source=VGroup(*self.arrows_o2[-2:]),   # π*₂p 上的两个单箭头（未成对）
            center=[3.30, 1.72, 0.0],
            radius=0.58,
            scale=2.6,
            color=GOLD,
            connect=False,
        )
        cue(self, "ping")
        self.play(
            FadeOut(self.arrows_he2),
            FadeIn(self.arrows_o2),
            ReplacementTransform(self.readout_he2, self.readout_o2),
            FadeIn(self.note_o2),
            FadeIn(self.lens),
            vfx.pulse_rings(
                point=[MO_MO_X - 0.43, MO_LEVEL_Y["pi2*"], 0.0],
                color=GOLD,
                n=2,
                r1=0.75,
                run_time=0.55,
            ),
            run_time=0.55,
        )
        # V3：O₂ 键级数值滚动 0 -> 2（顺磁性）
        self.play(
            vfx.roll_counter(
                self.readout_o2.bo_counter, 0, 2, run_time=0.8, scene=self, sound="tick"
            ),
            run_time=0.8,
        )

        # V3 历史锚点：替换原 1.5s 静止（右上角横向窄条，不压读数栏）
        card = history_strip(
            "1927", "马利肯", "R. S. Mulliken", "1896 – 1986", "芝加哥", era="III"
        )
        cue(self, "chime")
        self.play(FadeIn(card, shift=LEFT * 0.25), run_time=0.55)
        self.wait(1.05)
        self.play(FadeOut(card, shift=RIGHT * 0.15), run_time=0.45)
        self.remove(card)

    # ───────── 相 3：离域（苯的 π 电子云） ─────────
    def _delocalization(self) -> None:
        pts, bright, _ = huckel_benzene_pi(n_points=q(420, 900))
        ring = make_glow_cloud(
            pts,
            color=GOLD,
            brightness=bright,
            core_px=3.0,
            halo_px=8.0,
            bg=BG,
        )
        ring.shift(UP * 0.42)

        hexa = VGroup()
        verts = np.array(
            [
                [1.42 * math.cos(math.pi / 2 + j * math.pi / 3),
                 0.42 + 1.42 * math.sin(math.pi / 2 + j * math.pi / 3),
                 0.0]
                for j in range(6)
            ]
        )
        for i in range(6):
            hexa.add(
                Line(verts[i], verts[(i + 1) % 6], stroke_width=1.4, color=DIM)
                .set_opacity(0.75)
            )
        carbons = VGroup(
            *[make_glow_dot(verts[i], radius=0.055, color=GOLD) for i in range(6)]
        )
        mol = chem(r"\ce{C6H6}", font_size=26)
        mol.move_to([0.0, -1.48, 0.0])
        word = en_text("delocalized", font_size=15, color=GOLD)
        word.move_to([0.0, -1.84, 0.0])
        self.benzene = Group(ring, hexa, carbons)
        self.benzene_label = VGroup(mol, word)

        self.play(
            FadeOut(self.axis_group),
            FadeOut(self.ao_group),
            FadeOut(self.corr_group),
            FadeOut(self.mo_lines),
            FadeOut(self.mo_labels),
            FadeOut(self.arrows_o2),
            FadeOut(self.readout_o2),
            FadeOut(self.note_o2),
            FadeOut(self.ins_bo),       # V3：键级铭文在进苯段前退场，不留到片尾
            FadeOut(self.lens),         # V3：π* 放大镜随之退场，不带到苯段
            run_time=0.8,
            rate_func=EASE,
        )
        self.remove(
            self.axis_group, self.ao_group, self.corr_group,
            self.mo_lines, self.mo_labels, self.arrows_o2, self.readout_o2, self.note_o2,
            self.ins_bo, self.lens,
        )
        self.play(FadeIn(self.benzene), FadeIn(self.benzene_label), run_time=1.1,
                  rate_func=EASE)
        # V3 尺度穿刺：苯环冲向晶格尺度再回落
        self.play(
            *vfx.zoom_through(
                self,
                factor=2.2,
                center=[0.0, 0.42, 0.0],
                run_time=0.6,
                peak=0.40,
                exclude=(self.plaque, self.bar, self.benzene_label),
            ),
            run_time=0.6,
        )
        self.play(
            self.benzene.animate.scale(1 / 2.2, about_point=[0.0, 0.42, 0.0]),
            run_time=0.4,
        )
        self.wait(1.0)


# ═══════════════════════ 9B · 杂化轨道 ═══════════════════════
class Hybridization(Scene):
    """1931 · 杂化轨道：s 与 p 的线性组合 → sp / sp2 / sp3 与键角。"""

    def construct(self) -> None:
        apply_era(self, "III")
        plaque, bar = build_hud(
            13,
            "1931 · 杂化轨道",
            "Hybrid Orbitals · sp, sp², sp³",
            "III",
        )
        stardust = make_stardust(n=q(70, 160), seed=7, bg=BG)
        self.add(stardust)

        open_from_black(
            self,
            FadeIn(plaque, shift=DOWN * 0.12),
            FadeIn(bar),
            FadeIn(stardust),
            run_time=0.8,
        )

        self._parent_orbitals()
        self._hybrid_columns()
        self._angles()
        self._molecules()
        self._highlight_sp3()

        print("SAFE 9B:", safe_report(
            plaque, bar, self.ins_sp3, self.symbols, self.formulas, self.angle_labels
        ))

        # V3 结尾重影修复：
        #   · self.parents / self.parent_labels / self.ins_hyb 已在 _hybrid_columns()
        #     里淡出并 remove，这里不再传入（否则是"引用场景外对象"的死引用）；
        #   · FadeOut 会在 clean_up_from_scene 把样式复原（可能瞬间弹回），
        #     故改用 fade_to_invisible + 兜底 remove，杜绝重影。
        close_to_black(
            self,
            FadeOut(stardust),        # 星尘 / 点云是 PMobject：只有 FadeOut 能改写 rgba
            FadeOut(self.clouds),
            *fade_to_invisible(
                plaque,
                bar,
                self.centers,
                self.terminals,
                self.bonds,
                self.symbols,
                self.arcs,
                self.angle_labels,
                self.formulas,
                self.sp3_glow,
                self.ins_sp3,
            ),
            run_time=0.9,
        )
        self.remove(
            plaque,
            bar,
            stardust,
            self.clouds,
            self.centers,
            self.terminals,
            self.bonds,
            self.symbols,
            self.arcs,
            self.angle_labels,
            self.formulas,
            self.sp3_glow,
            self.ins_sp3,
        )

    # ───────── 相 1：母轨道 s 与 p ─────────
    def _parent_orbitals(self) -> None:
        n_pts = q(320, 820)

        xyz1, psi1, dens1 = physics.sample_orbital(1, 0, 0, n_pts, seed=42)
        pts1 = fit_cloud(xyz1, radius=1.00, percentile=96.0, n_keep=n_pts)
        b1 = np.clip((dens1 / dens1.max()) ** 0.30, 0.42, 1.0)
        s_cloud = make_glow_cloud(
            np.column_stack([pts1[:, 0], pts1[:, 1], np.zeros(n_pts)]),
            color=ACCENT,
            brightness=b1,
            bg=BG,
        )
        s_cloud.shift(LEFT * 2.45 + UP * 0.45)

        xyz2, psi2, dens2 = physics.sample_orbital(2, 1, 0, n_pts, seed=42)
        pts2 = fit_cloud(xyz2, radius=1.00, percentile=96.0, n_keep=n_pts)
        p_colors = [ACCENT if v >= 0 else MAGENTA for v in psi2]
        b2 = np.clip((dens2 / dens2.max()) ** 0.30, 0.40, 1.0)
        p_cloud = make_glow_cloud(
            np.column_stack([pts2[:, 0], pts2[:, 2], np.zeros(n_pts)]),
            colors=p_colors,
            brightness=b2,
            bg=BG,
        )
        p_cloud.shift(RIGHT * 2.45 + UP * 0.45)

        self.parents = Group(s_cloud, p_cloud)

        plus = MathTex("+", font_size=42, color=DIM)
        plus.move_to([0.0, 0.45, 0.0])
        lab_s = MathTex(r"1s", font_size=24, color=DIM)
        lab_s.move_to([-2.45, -0.66, 0.0])
        lab_p = MathTex(r"2p_z", font_size=24, color=DIM)
        lab_p.move_to([2.45, -0.66, 0.0])
        self.parent_labels = VGroup(plus, lab_s, lab_p)

        self.ins_hyb = inscription(
            r"\psi_{\mathrm{hyb}} = \tfrac{1}{\sqrt{n}}\,\psi_s"
            r" + \sqrt{\tfrac{n-1}{n}}\,\psi_{p}",
            font_size=28,
        )

        self.play(FadeIn(self.parents), run_time=1.3, rate_func=EASE)
        self.play(FadeIn(self.parent_labels), FadeIn(self.ins_hyb), run_time=0.9)
        self.wait(2.1)

    # ───────── 相 2：三种杂化轨道 ─────────
    def _build_column(self, index: int, spec: dict):
        """生成一栏：杂化轨道点云 + 中心原子 + 末端原子 + 键线。"""
        x0 = HYB_COL_X[index]
        dirs3 = np.array(spec["dirs"])
        beta = spec["beta"]
        n_hybrid = spec["n"]

        cloud_group = Group()
        term_group = VGroup()
        bond_group = VGroup()
        screen_dirs = []

        for k, u in enumerate(dirs3):
            pts, dens = sample_hybrid(
                u, n_hybrid, HYB_ZETA, q(360, 1000), dims=2 if spec["planar"] else 3
            )
            fitted = fit_cloud(
                pts, radius=HYB_CLOUD_R, percentile=94.0, n_keep=len(pts)
            )
            if spec["planar"]:
                xy = fitted[:, :2]
                depth = np.zeros(len(fitted))
            else:
                b = math.radians(beta)
                e1 = np.array([math.cos(b), 0.0, -math.sin(b)])
                e2 = np.array([0.0, 1.0, 0.0])
                nhat = np.array([math.sin(b), 0.0, math.cos(b)])
                xy = np.column_stack([fitted @ e1, fitted @ e2])
                depth = fitted @ nhat
            # 亮度 = 概率密度（凸显主瓣）× 景深（近亮远暗）
            bright = np.clip((dens / max(dens.max(), 1e-12)) ** 0.45, 0.08, 1.0)
            if not spec["planar"]:
                d_lo, d_hi = float(depth.min()), float(depth.max())
                norm = (depth - d_lo) / max(d_hi - d_lo, 1e-9)
                bright = bright * (0.45 + 0.55 * norm)
            cloud = make_glow_cloud(
                np.column_stack([xy[:, 0], xy[:, 1], np.zeros(len(xy))]),
                color=spec["color"],
                brightness=bright,
                core_px=3.0,
                halo_px=8.0,
                bg=BG,
            )
            cloud.shift([x0, HYB_DIAG_Y, 0.0])
            cloud_group.add(cloud)

            sdir, sdepth = project_dir(u, beta)
            screen_dirs.append(sdir)
            end = np.array([x0, HYB_DIAG_Y, 0.0]) + np.append(sdir * HYB_BOND, 0.0)
            center = np.array([x0, HYB_DIAG_Y, 0.0])
            if sdepth < -1e-6:
                line = DashedVMobject(
                    Line(center, end), num_dashes=9, color=STEEL, stroke_width=1.4
                )
            else:
                line = Line(center, end, stroke_width=1.4, color=STEEL)
            bond_group.add(line)
            atom_color = (
                spec["color"] if sdepth > -1e-6 else mix_colors(BG, spec["color"], 0.45)
            )
            term_group.add(make_glow_dot(end, radius=0.052, color=atom_color))

        return cloud_group, term_group, bond_group, screen_dirs

    def _hybrid_columns(self) -> None:
        specs = [
            dict(
                n=2, zeta=HYB_ZETA, beta=0.0, planar=True, color=ACCENT,
                dirs=[(1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)],
                angle=180.0, angle_tex=r"180^\circ", mol=r"\ce{BeCl2}",
            ),
            dict(
                n=3, zeta=HYB_ZETA, beta=0.0, planar=True, color=ACCENT,
                dirs=[
                    (0.0, 1.0, 0.0),
                    (-0.8660254038, -0.5, 0.0),
                    (0.8660254038, -0.5, 0.0),
                ],
                angle=120.0, angle_tex=r"120^\circ", mol=r"\ce{BF3}", label_r=0.76,
            ),
            dict(
                n=4, zeta=HYB_ZETA, beta=20.0, planar=False, color=VIOLET,
                dirs=[tuple(d) for d in TET_DIRS],
                angle=109.47, angle_tex=r"109.5^\circ", mol=r"\ce{CH4}",
                label_r=1.02, arc_span=109.47,
            ),
        ]

        self.clouds = Group()
        self.centers = VGroup()
        self.terminals = VGroup()
        self.bonds = VGroup()
        self.symbols = VGroup()
        self.arcs = VGroup()
        self.angle_labels = VGroup()
        self.formulas = VGroup()
        self.screen_dirs = []

        for i, spec in enumerate(specs):
            x0 = HYB_COL_X[i]
            cloud, terms, bonds, sdirs = self._build_column(i, spec)
            self.clouds.add(cloud)
            self.terminals.add(terms)
            self.bonds.add(bonds)
            self.centers.add(
                make_glow_dot([x0, HYB_DIAG_Y, 0.0], radius=0.062, color=GOLD)
            )
            sym = MathTex(
                ["sp", r"sp^2", r"sp^3"][i], font_size=34, color=spec["color"]
            )
            sym.move_to([x0, HYB_SYM_Y, 0.0])
            self.symbols.add(sym)
            self.screen_dirs.append(sdirs)

            # 键角弧线（用投影后的方向，sp3 取画面平面内的两条）
            if i == 2:
                d1, d2 = sdirs[0], sdirs[1]
            else:
                d1, d2 = sdirs[0], sdirs[1]
            arc, mid = arc_between(
                d1, d2, HYB_ARC_R, GOLD, span_deg=spec.get("arc_span")
            )
            arc.move_to([x0, HYB_DIAG_Y, 0.0])
            if i == 2:
                # V3：109.5° 改成可滚动数值（DecimalNumber），数值狂飙后定格在 109.5
                lab = vfx.make_counter(
                    108.0,
                    decimals=1,
                    font_size=24,
                    color=GOLD,
                    unit="°",
                    unit_font_size=15,
                )
            else:
                lab = MathTex(spec["angle_tex"], font_size=24, color=GOLD)
            lab_r = spec.get("label_r", HYB_LABEL_R)
            lab.move_to(
                [
                    x0 + lab_r * math.cos(mid),
                    HYB_DIAG_Y + lab_r * math.sin(mid),
                    0.0,
                ]
            )
            self.arcs.add(arc)
            self.angle_labels.add(lab)

            f = chem(spec["mol"], font_size=26)
            f.move_to([x0, HYB_FORM_Y, 0.0])
            self.formulas.add(f)

        # 母轨道退场，三栏杂化轨道登场
        self.play(FadeOut(self.parents), FadeOut(self.parent_labels),
                  FadeOut(self.ins_hyb), run_time=0.9)
        self.remove(self.parents, self.parent_labels, self.ins_hyb)
        self.play(
            LaggedStart(
                FadeIn(self.symbols),
                FadeIn(self.clouds),
                FadeIn(self.centers),
                FadeIn(self.terminals),
                FadeIn(self.bonds),
                lag_ratio=0.35,
            ),
            run_time=2.4,
            rate_func=EASE,
        )
        self.wait(1.4)

    # ───────── 相 3：键角与分子式（分两步浮现） ─────────
    def _angles(self) -> None:
        # 弧线：自然错峰 = 1.0 + 0.4 + 0.4 = 1.8（原来 1.3 会把第三条弧截断后跳满）
        self.play(LaggedStart(*[Create(a) for a in self.arcs], lag_ratio=0.4),
                  run_time=1.8)
        # 键角数值：180° / 120° 自然错峰 = 1.0 + 0.4 = 1.4
        self.play(LaggedStart(*[FadeIn(a) for a in self.angle_labels[:2]], lag_ratio=0.4),
                  run_time=1.4)
        # V3：109.5° 数值狂飙（DecimalNumber 滚动，最后定格 109.5）
        self.add(self.angle_labels[2])
        self.play(
            vfx.roll_counter(
                self.angle_labels[2], 108.0, 109.5, run_time=1.0, scene=self, sound="tick"
            ),
            run_time=1.0,
        )
        self.wait(1.4)

    def _molecules(self) -> None:
        self.play(LaggedStart(*[FadeIn(f) for f in self.formulas], lag_ratio=0.4),
                  run_time=1.1)
        self.wait(2.0)

    # ───────── 相 4：sp3 收束 ─────────
    def _highlight_sp3(self) -> None:
        x0 = HYB_COL_X[2]
        self.sp3_glow = make_soft_blob(
            center=[x0, HYB_DIAG_Y, 0.0], radius=1.55, color=GOLD, peak_opacity=0.16
        )
        self.sp3_glow.set_z_index(-1)
        self.ins_sp3 = inscription(
            r"sp^3 \;:\; \theta = \arccos\!\left(-\frac{1}{3}\right)"
            r" \approx 109.5^\circ"
        )
        # V3：sp / sp² 两栏点云向 sp³ 坍缩（视觉收束），sp³ 同时亮起脉冲波纹
        # whoosh 由 collapse 登记
        keep = [self.clouds[0], self.clouds[1]]
        centre = np.array([x0, HYB_DIAG_Y, 0.0])
        cue(self, "ping")     # sp³ 亮起的脉冲波纹
        self.play(
            FadeIn(self.sp3_glow),
            FadeIn(self.ins_sp3),
            vfx.collapse(keep, center=centre, run_time=0.8, scene=self),
            vfx.pulse_rings(point=centre, color=GOLD, n=3, r1=1.6, run_time=1.3),
            run_time=1.3,
        )
        # 复原：sp / sp² 两栏回到原位（三栏并列，sp³ 亮起）
        self.play(
            *[c.animate.scale(25.0, about_point=centre) for c in keep],
            run_time=0.6,
        )

        # V3 历史锚点 + 金句：替换原 3.0s 静止（顶部横带，左右错开）
        card = history_strip(
            "1931", "鲍林", "Linus Pauling", "1901 – 1994", "帕萨迪纳", era="III"
        )
        quote = quote_strip(
            "杂化：数学为化学键找到了形状",
            "hybridization — geometry from linear algebra",
        )
        cue(self, "chime")
        self.play(
            FadeIn(card, shift=LEFT * 0.25),
            FadeIn(quote, shift=DOWN * 0.12),
            run_time=0.55,
        )
        self.wait(1.05)
        self.play(
            FadeOut(card, shift=RIGHT * 0.15),
            FadeOut(quote, shift=UP * 0.10),
            run_time=0.45,
        )
        self.remove(card, quote)


# ─────────────────────── 模块自检入口 ───────────────────────
if __name__ == "__main__":
    print("tetra dirs:\n", TET_DIRS)
    print("tetra angle deg:", math.degrees(math.acos(-1.0 / 3.0)))
    for n_hybrid in (2, 3, 4):
        u = np.array([1.0, 0.0, 0.0])
        line = np.linspace(-0.6, 0.6, 7)
        psi = hybrid_psi(np.column_stack([line, np.zeros(7), np.zeros(7)]), u, n_hybrid,
                         HYB_ZETA)
        print(f"n={n_hybrid} nodal radius:", line[np.argmin(np.abs(psi))])
    pts, bright, ang = huckel_benzene_pi(n_points=200)
    print("benzene points:", pts.shape, "brightness range:",
          float(bright.min()), float(bright.max()))
