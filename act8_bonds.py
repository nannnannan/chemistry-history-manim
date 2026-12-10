# -*- coding: utf-8 -*-
"""
act8_bonds.py — Act 8 · 终幕：电子云交叠、化学键与量子几何（1927–Present）

  8A MorseBond         [2D Scene]        氢 1s 电子云交叠 + 真实 Morse 势能曲线联动
                                        → 相长叠加成键（落入 R_e 势阱）→ 反键相消（核间节面）
  8B TetrahedralFinale [3D ThreeDScene]  碳原子真实 sp³ 正四面体（109.5°）
                                        → 金色“火之正四面体”古希腊猜想呼应 → 金刚石型晶格星阵

物理来源：
  * 电子云密度：physics.h2_atomic_density（远距离未相互作用极限）/ physics.h2_density(sign=+1 成键,
    sign=-1 反键)
  * 势能曲线：physics.morse_potential（R 单位 Å，V 单位 eV）；反键支取同参数的纯排斥指数支
    V*(R) = D_e·e^(−a(R−R_e))（始终排斥、无低谷），参数同样取自 physics.H2_MORSE
  * 键角：θ = arccos(−1/3) ≈ 109.47°（正四面体精确值）

Soundtrack Cue（配乐情绪与节拍建议）
  器乐   ：大提琴持续长音 + 温热合成器铺底 + 极轻玻璃高频（相长叠加时加入琶音）；
            反键段撤掉高频，只留低频与不安的半音摩擦音。
  情绪弧线：①「两团孤立的雾」双原子分开 → ②「靠拢」Morse 曲线下滑、低音脉冲如心跳
            → ③「成键」在势阱底部一记暖钢琴和弦（= 4.75 eV 键能释放）
            → ④「反键」节拍抽空，只剩一条上扬的排斥曲线 → ⑤「升维」弦乐齐奏推开至 3D 终章。
  节拍建议：低音脉冲与核间距 R 的动画同步（约每 1.2 秒一次）；成键和弦精确落在 R = 0.74 Å
            势阱底点那一帧；反键段的高频撤除与核间节面出现同步。
  卡点预估（8A 按实测 52.2 s 时间轴）：成键落点 R = 0.74 Å ≈ 00:22，
            反键核间节面 ≈ 00:30，ψ₋ 铭文 ≈ 00:42，终帧凝视 00:46–00:51。
  8B（实测 49.1 s）：sp³ 正四面体成形 ≈ 00:10，金色“火之正四面体”古希腊呼应 ≈ 00:15，
            分子 → 链（拉远）≈ 00:27，晶格星阵铺开（终章高潮）≈ 00:33，
            片尾环绕凝视 00:39–00:45 后落黑。
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import (
    DOWN,
    ORIGIN,
    PI,
    Axes,
    Create,
    DashedVMobject,
    Dot3D,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    Line3D,
    MathTex,
    Scene,
    ThreeDScene,
    VGroup,
    ValueTracker,
    VMobject,
)

import physics
from common import (
    EASE,
    DensityField,
    apply_era,
    build_hud,
    close_to_black,
    en_text,
    fit_cloud_to_frame,
    inscription,
    lock_hud,
    lock_only,
    make_glow_cloud,
    make_glow_dot,
    make_platonic,
    make_stardust,
    mix_colors,
    open_from_black,
    q,
    safe_report,
)

BG = "#04060D"
ACCENT = "#38E8FF"        # 量子电光青（成键）
MAGENTA = "#FF4D8D"       # 负相位品红（反键）
GOLD = "#FFD166"           # 光子金
ANCIENT_GOLD = "#D4AF37"   # 炼金暗金（柏拉图正多面体）
STEEL = "#4E627A"
DIM = "#8FA3B8"

# ───────────────── 8A：MorseBond 版面常量 ─────────────────
FIELD_X = (-6.30, 0.70)
FIELD_Y = (-0.35, 2.45)
FIELD_CX = 0.5 * (FIELD_X[0] + FIELD_X[1])
FIELD_CY = 0.5 * (FIELD_Y[0] + FIELD_Y[1])
ANG_PER_UNIT = 0.90          # 场景单位 / 埃
R_FAR = 3.40                 # 初始核间距（Å）
R_E = float(physics.H2_MORSE["Re"])   # 0.74 Å
R_ANTI_END = 2.40            # 反键段拉开到的核间距

AX_CENTER = np.array([4.00, 0.10, 0.0])
AX_XLEN, AX_YLEN = 4.30, 4.30
R_AX_MAX = 4.5
V_AX_MIN, V_AX_MAX = -6.0, 8.0

# ───────────────── 8B：TetrahedralFinale 版面常量 ─────────────────
BOND_LEN = 1.45              # sp³ 键长（场景单位）
TET_DIRS = np.array(
    [[1.0, 1.0, 1.0], [1.0, -1.0, -1.0], [-1.0, 1.0, -1.0], [-1.0, -1.0, 1.0]]
)
TET_DIRS = TET_DIRS / np.linalg.norm(TET_DIRS, axis=1, keepdims=True)
TET_ANGLE = float(np.arccos(-1.0 / 3.0))   # 109.47°


def smoothstep(t: float) -> float:
    t = float(np.clip(t, 0.0, 1.0))
    return t * t * (3.0 - 2.0 * t)


def anti_potential(r):
    """反键（σ*）势能支：同 Morse 参数下的纯排斥指数支，始终为正、无低谷。"""
    De = physics.H2_MORSE["De"]
    a = physics.H2_MORSE["a"]
    Re = physics.H2_MORSE["Re"]
    return De * np.exp(-a * (np.asarray(r, dtype=float) - Re))


def make_glow_dot3d(point, radius: float = 0.09, color: str = ACCENT) -> VGroup:
    """3D 发光点：实心球核 + 两层低不透明度光晕（球体在 3D 中始终是正圆）。

    球面分辨率取 5×5：Cairo 下 Sphere 的面片数 = u×v，8×8 会让预览帧率明显下降。
    """
    core = Dot3D(point=point, radius=radius, color=color, resolution=(6, 6))
    core.set_stroke(width=0, opacity=0)
    halo1 = Dot3D(point=point, radius=radius * 2.3, color=color, resolution=(6, 6))
    halo1.set_fill(color, opacity=0.22)
    halo1.set_stroke(width=0, opacity=0)
    halo2 = Dot3D(point=point, radius=radius * 3.8, color=color, resolution=(6, 6))
    halo2.set_fill(color, opacity=0.08)
    halo2.set_stroke(width=0, opacity=0)
    return VGroup(halo2, halo1, core)


def extract_tetra_vertices(group: VGroup) -> np.ndarray:
    """从 make_platonic('tetrahedron') 的面片里取回 4 个真实顶点（保证与 sp³ 键方向完全重合）。"""
    seen = []
    for poly in group:
        for p in poly.points:
            key = tuple(np.round(p, 6))
            if key not in seen:
                seen.append(key)
    arr = np.array(seen, dtype=float)
    if len(arr) == 0:
        return TET_DIRS.copy()
    norms = np.linalg.norm(arr, axis=1)
    rmax = float(norms.max())
    corners = arr[norms > 0.99 * rmax]
    out: list = []
    for c in corners:
        if not any(np.allclose(c, o, atol=1e-6) for o in out):
            out.append(c)
    if len(out) != 4:
        return TET_DIRS.copy()
    return np.array(out)


def diamond_sites(a: float, cutoff: float) -> np.ndarray:
    """金刚石型晶格点阵（原点为某个 sp³ 中心，第一近邻距离 = a√3/4）。"""
    lattice = np.array([[0.0, 0.5, 0.5], [0.5, 0.0, 0.5], [0.5, 0.5, 0.0]])
    basis = [np.zeros(3), np.array([0.25, 0.25, 0.25])]
    sites = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            for k in range(-2, 3):
                base = a * (i * lattice[0] + j * lattice[1] + k * lattice[2])
                for b in basis:
                    p = base + a * b
                    if np.linalg.norm(p) <= cutoff + 1e-9:
                        sites.append(p)
    return np.array(sites)


def diamond_bonds(sites: np.ndarray, a: float) -> list:
    """最近邻连接（距离 ≤ 0.45a；真实金刚石最近邻距离 = a√3/4 ≈ 0.433a）。返回索引对 (i, j)。"""
    out = []
    limit = 0.45 * a
    for i in range(len(sites)):
        for j in range(i + 1, len(sites)):
            if np.linalg.norm(sites[i] - sites[j]) <= limit:
                out.append((i, j))
    return out


# ═════════════════════════ 8A · MorseBond（2D） ═════════════════════════
class MorseBond(Scene):
    """氢 1s 电子云交叠 → 真实 Morse 势能曲线 → 成键 / 反键对比。"""

    def construct(self) -> None:
        apply_era(self, "III")
        plaque, bar = build_hud(
            8,
            "1927–Present · 化学键与量子几何",
            "Quantum Bonds & Molecular Universe",
            "III",
        )
        open_from_black(self, FadeIn(plaque, shift=DOWN * 0.12), FadeIn(bar), run_time=0.8)

        self.R = ValueTracker(R_FAR)
        self.anti_w = ValueTracker(0.0)

        self._build_cloud()
        self._build_axes()
        self._approach()
        self._antibond()

        print("SAFE:", safe_report(plaque, bar, self.ins_bond))
        close_to_black(
            self,
            FadeOut(
                Group(          # DensityField 是 ImageMobject，必须用 Group 混合分组
                    plaque,
                    bar,
                    self.field,
                    self.nuclei,
                    self.bond_axis,
                    self.mid_glow,
                    self.axes_group,
                    self.dot,
                    self.drop,
                    self.re_group,
                    self.ins_bond,
                )
            ),
            run_time=0.9,
        )

    # ───────── 电子云场 ─────────
    def _build_cloud(self) -> None:
        def density_fn(X, Y):
            Xa = (X - FIELD_CX) / ANG_PER_UNIT
            Ya = (Y - FIELD_CY) / ANG_PER_UNIT
            R = float(self.R.get_value())
            w_bond = smoothstep((2.60 - R) / (2.60 - 1.60))
            atomic = physics.h2_atomic_density(Xa, Ya, R)
            molecular = physics.h2_density(Xa, Ya, R, sign=1)
            bonding = (1.0 - w_bond) * atomic + w_bond * molecular
            antibonding = physics.h2_density(Xa, Ya, R, sign=-1)
            w = float(self.anti_w.get_value())
            return (1.0 - w) * bonding + w * antibonding

        self.field = DensityField(
            density_fn,
            x_range=FIELD_X,
            y_range=FIELD_Y,
            grid_w=q(170, 340),
            grid_h=q(150, 300),
            color=ACCENT,
            gamma=0.55,
            edge_fade=0.26,
        )

        self.nuclei = VGroup(
            make_glow_dot(ORIGIN, radius=0.075, color=GOLD),
            make_glow_dot(ORIGIN, radius=0.075, color=GOLD),
        )
        self.bond_axis = Line(
            [FIELD_CX - 1.5, FIELD_CY, 0.0], [FIELD_CX + 1.5, FIELD_CY, 0.0],
            stroke_width=1.0, color=STEEL,
        ).set_opacity(0.7)

        self.mid_glow = make_glow_dot([FIELD_CX, FIELD_CY, 0.0], radius=0.10, color=ACCENT)
        self.mid_glow.set_opacity(0.0)

        def nuclei_updater(m, dt):
            R = float(self.R.get_value())
            dx = 0.5 * R * ANG_PER_UNIT
            m[0].move_to([FIELD_CX - dx, FIELD_CY, 0.0])
            m[1].move_to([FIELD_CX + dx, FIELD_CY, 0.0])

        self.nuclei.add_updater(nuclei_updater)

        def axis_updater(m, dt):
            R = float(self.R.get_value())
            dx = 0.5 * R * ANG_PER_UNIT
            m.set_points_by_ends(
                [FIELD_CX - dx, FIELD_CY, 0.0], [FIELD_CX + dx, FIELD_CY, 0.0]
            )

        self.bond_axis.add_updater(axis_updater)

        def field_updater(m, dt):
            m.field_color = mix_colors(ACCENT, MAGENTA, float(self.anti_w.get_value()))
            m.refresh()

        self.field.add_updater(field_updater)

        self.play(FadeIn(self.field), FadeIn(self.nuclei), Create(self.bond_axis), run_time=1.8)
        self.wait(2.4)

    # ───────── Morse 势能坐标系 ─────────
    def _build_axes(self) -> None:
        axes = Axes(
            x_range=[0.0, R_AX_MAX, 1.0],
            y_range=[V_AX_MIN, V_AX_MAX, 2.0],
            x_length=AX_XLEN,
            y_length=AX_YLEN,
            axis_config={
                "include_numbers": False,
                "include_ticks": True,
                "color": STEEL,
                "stroke_width": 1.2,
                "tip_shape": None,
            },
            tips=False,
        ).move_to(AX_CENTER)
        self.axes = axes

        xlabels = VGroup()
        for r in (0, 1, 2, 3, 4):
            p = axes.c2p(r, V_AX_MIN)
            t = en_text(str(r), font_size=13, color=DIM)
            t.move_to([p[0], p[1] - 0.21, 0.0])
            xlabels.add(t)

        ylabels = VGroup()
        for v in (-6, -4, -2, 0, 2, 4, 6, 8):
            p = axes.c2p(0.0, v)
            t = en_text(str(v), font_size=13, color=DIM)
            t.move_to([p[0] - 0.22, p[1], 0.0])
            ylabels.add(t)

        xtitle = en_text("R / Å", font_size=15, color="#B9C7D8")
        xtitle.move_to([AX_CENTER[0], AX_CENTER[1] - AX_YLEN / 2 - 0.52, 0.0])
        ytitle = en_text("V / eV", font_size=15, color="#B9C7D8")
        ytitle.move_to([AX_CENTER[0] - AX_XLEN / 2, AX_CENTER[1] + AX_YLEN / 2 + 0.20, 0.0])

        self.bond_curve = axes.plot(
            lambda r: float(physics.morse_potential(r)),
            x_range=[0.0, R_AX_MAX],
            color=ACCENT,
            stroke_width=3.0,
        )
        self.anti_curve = axes.plot(
            anti_potential,
            x_range=[0.55, R_AX_MAX],
            color=MAGENTA,
            stroke_width=2.6,
        )
        self.anti_curve.set_fill(opacity=0.0)
        self.anti_curve.set_stroke(opacity=0.0)

        self.dot = make_glow_dot(
            axes.c2p(R_FAR, float(physics.morse_potential(R_FAR))), radius=0.075, color=ACCENT
        )
        self.drop = Line(
            axes.c2p(R_FAR, V_AX_MIN), axes.c2p(R_FAR, float(physics.morse_potential(R_FAR))),
            stroke_width=1.0, color=STEEL,
        ).set_opacity(0.55)

        def dot_updater(m, dt):
            R = float(self.R.get_value())
            w = float(self.anti_w.get_value())
            v = (1.0 - w) * float(physics.morse_potential(R)) + w * float(anti_potential(R))
            m.move_to(self.axes.c2p(R, v))
            m.set_color(mix_colors(ACCENT, MAGENTA, w))

        def drop_updater(m, dt):
            R = float(self.R.get_value())
            w = float(self.anti_w.get_value())
            v = (1.0 - w) * float(physics.morse_potential(R)) + w * float(anti_potential(R))
            m.set_points_by_ends(self.axes.c2p(R, V_AX_MIN), self.axes.c2p(R, v))

        self.dot.add_updater(dot_updater)
        self.drop.add_updater(drop_updater)

        # 平衡键长 R_e 标注
        re_x = axes.c2p(R_E, 0.0)[0]
        re_bottom = axes.c2p(R_E, V_AX_MIN)
        re_top = axes.c2p(R_E, float(physics.morse_potential(R_E)))
        re_line = DashedVMobject(
            Line([re_x, re_bottom[1], 0.0], [re_x, re_top[1], 0.0]),
            num_dashes=22,
            color=STEEL,
        ).set_opacity(0.75)
        re_label = MathTex(r"R_e", font_size=16, color="#B9C7D8")
        re_label.move_to([re_x + 0.24, axes.c2p(0.0, 0.9)[1], 0.0])
        re_min = make_glow_dot(re_top, radius=0.055, color=ACCENT)
        self.re_group = VGroup(re_line, re_label, re_min)

        self.axes_group = VGroup(
            axes, xlabels, ylabels, xtitle, ytitle, self.bond_curve, self.anti_curve,
            self.dot, self.drop, self.re_group,
        )

        self.play(
            Create(axes), FadeIn(xlabels), FadeIn(ylabels), FadeIn(xtitle), FadeIn(ytitle),
            run_time=1.6,
        )
        self.play(
            Create(self.bond_curve), FadeIn(self.dot), FadeIn(self.drop), FadeIn(self.re_group),
            run_time=1.4,
        )
        self.wait(2.2)

    # ───────── 成键：靠近并落入势阱 ─────────
    def _approach(self) -> None:
        self.play(self.R.animate.set_value(R_E), run_time=8.5, rate_func=EASE)
        self.wait(2.4)

        self.ins_bond = inscription(
            r"V(R) = D_e\left(1 - e^{-a(R-R_e)}\right)^2 - D_e"
        )
        self.play(FadeIn(self.ins_bond), FadeIn(self.mid_glow), run_time=1.2)

        def pulse(m, dt):
            t = 0.5 + 0.5 * math.sin(self.time * 2.4)
            m.set_opacity(0.35 + 0.45 * t)

        self.mid_glow.add_updater(pulse)
        self.wait(3.0)
        self.mid_glow.clear_updaters()
        self.play(self.mid_glow.animate.set_opacity(0.85), run_time=0.9)
        self.wait(2.0)

    # ───────── 反键：相消、节面与排斥势能 ─────────
    def _antibond(self) -> None:
        self.play(
            self.anti_w.animate.set_value(1.0),
            self.bond_curve.animate.set_stroke(opacity=0.45),
            FadeOut(self.mid_glow),
            run_time=1.6,
            rate_func=EASE,
        )
        self.play(self.anti_curve.animate.set_stroke(opacity=1.0), run_time=1.4)
        self.wait(1.6)

        self.play(self.R.animate.set_value(R_ANTI_END), run_time=6.5, rate_func=EASE)
        self.wait(2.2)

        self.ins_anti = inscription(r"\psi_- = \psi_A - \psi_B")
        self.play(FadeOut(self.ins_bond), FadeIn(self.ins_anti), run_time=1.1)
        self.wait(2.8)

        # 终帧凝视：成键势阱与反键排斥曲线同框
        self.play(self.bond_curve.animate.set_stroke(opacity=1.0), run_time=1.0)
        self.wait(2.6)
        self.play(FadeOut(self.ins_anti), run_time=0.7)
        self.wait(1.4)


# ═════════════════════════ 8B · TetrahedralFinale（3D） ═════════════════════════
class TetrahedralFinale(ThreeDScene):
    """碳原子 sp³ 正四面体 → 古希腊“火之正四面体”呼应 → 金刚石型晶格星阵。"""

    def construct(self) -> None:
        apply_era(self, "III")
        self.set_camera_orientation(phi=66 * PI / 180, theta=-38 * PI / 180)

        plaque, bar = build_hud(
            8,
            "1927–Present · 化学键与量子几何",
            "Quantum Bonds & Molecular Universe",
            "III",
        )
        stardust = make_stardust(
            n=q(130, 300), seed=7, bg=BG, color="#8FA3B8", y_range=(-2.75, 2.75)
        )
        # 开场即在场的 HUD：标牌 / 时间条 / 星尘
        lock_hud(self, plaque, bar, stardust)

        # 延后出现的元素：只登记固定在镜头平面，不加入场景
        self.ins = inscription(
            r"sp^3\;:\;\theta = \arccos\!\left(-\frac{1}{3}\right) \approx 109.5^\circ"
        )
        self.angle_label = MathTex(r"109.5^\circ", font_size=26, color=GOLD)
        lock_only(self, self.ins, self.angle_label)

        open_from_black(
            self,
            FadeIn(plaque, shift=DOWN * 0.12),
            FadeIn(bar),
            FadeIn(stardust),
            run_time=0.9,
        )

        self._prepare_lattice()   # 先用 zoom=1.0 的相机拟合晶格，各阶段再推近 / 拉远
        self._build_methane()
        self._greek_echo()
        self._lattice()

        print("SAFE:", safe_report(plaque, bar, self.ins, self.angle_label))
        close_to_black(
            self,
            FadeOut(
                Group(           # 含 PMobject 点云，混合分组必须用 Group
                    plaque,
                    bar,
                    stardust,
                    self.c_atom,
                    self.h_atoms,
                    self.bonds,
                    self.arc,
                    self.angle_label,
                    self.ins,
                    self.tetra,
                    self.lattice_cloud,
                    self.lattice_bonds,
                )
            ),
            run_time=1.0,
        )

    # ───────── 真实 sp³ 正四面体 ─────────
    def _build_methane(self) -> None:
        # 金色正四面体线框（古希腊“火”之形），其 4 个顶点即 sp³ 键方向
        self.tetra = make_platonic(
            "tetrahedron",
            edge_length=BOND_LEN * 4.0 / math.sqrt(6.0),
            color=ANCIENT_GOLD,
            fill_opacity=0.0,
            stroke_width=1.4,
        )
        verts = extract_tetra_vertices(self.tetra)
        dirs = verts / np.linalg.norm(verts, axis=1, keepdims=True)
        self.dirs = dirs
        h_pos = dirs * BOND_LEN

        self.c_atom = make_glow_dot3d(ORIGIN, radius=0.14, color=GOLD)
        self.h_atoms = VGroup(
            *[make_glow_dot3d(p, radius=0.085, color=ACCENT) for p in h_pos]
        )
        self.bonds = VGroup(
            *[
                Line3D(ORIGIN, p, thickness=0.016, color=ACCENT, resolution=12)
                for p in h_pos
            ]
        )

        # 键角弧线（两条键之间的真实夹角 = arccos(−1/3)）
        u, v = dirs[0], dirs[1]
        ang = float(np.arccos(np.dot(u, v)))
        arc_pts = []
        for t in np.linspace(0.0, 1.0, 64):
            p = (
                math.sin((1 - t) * ang) / math.sin(ang) * u
                + math.sin(t * ang) / math.sin(ang) * v
            )
            arc_pts.append(p * 0.60)
        self.arc = VMobject(color=GOLD, stroke_width=2.2).set_points_smoothly(np.array(arc_pts))
        self.arc_mid = 0.60 * (u + v) / float(np.linalg.norm(u + v))

        def angle_updater(m, dt):
            proj = self.camera.project_point(self.arc_mid)
            m.move_to([proj[0] + 1.05, proj[1] + 0.80, 0.0])

        self.angle_label.add_updater(angle_updater)
        self.angle_label.move_to([1.2, 1.0, 0.0])

        # 相机推近：碳原子在推近中浮现（镜头平面上的 HUD 不受影响）
        self.move_camera(
            phi=66 * PI / 180,
            theta=-38 * PI / 180,
            zoom=1.45,
            added_anims=[FadeIn(self.c_atom)],
            run_time=2.6,
            rate_func=EASE,
        )
        self.wait(2.4)
        self.play(LaggedStart(*[Create(b) for b in self.bonds], lag_ratio=0.25), run_time=1.8)
        self.play(FadeIn(self.h_atoms), run_time=0.9)
        self.wait(3.4)
        self.play(Create(self.arc), FadeIn(self.angle_label), run_time=1.2)
        self.wait(3.6)

    # ───────── 古希腊猜想的“火之正四面体”呼应 ─────────
    def _greek_echo(self) -> None:
        self.begin_ambient_camera_rotation(rate=0.14)
        self.play(FadeIn(self.tetra), run_time=2.0)
        self.wait(4.2)
        self.play(FadeOut(self.tetra), run_time=1.6)
        self.play(FadeIn(self.ins), run_time=1.2)
        self.wait(3.4)

    # ───────── 晶格几何（用 zoom=1.0 的相机拟合，保证投影后不压到底部公式） ─────────
    def _prepare_lattice(self) -> None:
        a = BOND_LEN / (math.sqrt(3.0) / 4.0)      # 第一近邻距离恰为键长
        sites = diamond_sites(a, cutoff=0.80 * a)
        bonds = diamond_bonds(sites, a)

        fitted = fit_cloud_to_frame(self, sites, half_y=2.40, half_x=6.00, percentile=99.0)
        center_idx = int(np.argmin(np.linalg.norm(fitted, axis=1)))
        fitted = fitted - fitted[center_idx]       # 保证中心原子仍在原点
        near = [
            i
            for i in range(len(fitted))
            if 1e-6 < float(np.linalg.norm(fitted[i])) < 1.70
        ]
        self.lattice_pts = fitted
        self.lattice_center = center_idx
        self.lattice_bond_pairs = bonds
        self.lattice_near = near

    # ───────── 延展为金刚石型晶格星阵 ─────────
    def _lattice(self) -> None:
        fitted = self.lattice_pts
        center_idx = self.lattice_center

        colors = [GOLD if i == center_idx else "#E0B95E" for i in range(len(fitted))]
        self.lattice_cloud = make_glow_cloud(
            fitted, colors=colors, core_px=8.0, halo_px=18.0, bg=BG
        )
        self.lattice_bonds = VGroup(
            *[
                Line3D(fitted[i], fitted[j], thickness=0.014, color="#8A7343", resolution=10)
                for i, j in self.lattice_bond_pairs
            ]
        )

        # 第一层：中心 C + 四个第一近邻 C（H 原子就地“变成”C，分子 → 链）
        chain_idx = [center_idx] + self.lattice_near
        self.chain_cloud = make_glow_cloud(
            fitted[chain_idx],
            colors=[GOLD if k == 0 else "#E0B95E" for k in range(len(chain_idx))],
            core_px=8.0,
            halo_px=18.0,
            bg=BG,
        )
        self.chain_bonds = VGroup(
            *[
                Line3D(
                    fitted[center_idx], fitted[i], thickness=0.016, color="#8A7343", resolution=10
                )
                for i in self.lattice_near
            ]
        )

        self.stop_ambient_camera_rotation()
        # move_camera() 自己会 play()，其它动画通过 added_anims 同步播放
        self.move_camera(
            phi=66 * PI / 180,
            theta=-26 * PI / 180,
            zoom=0.95,
            added_anims=[
                FadeIn(self.chain_cloud),
                FadeIn(self.chain_bonds),
                FadeOut(self.h_atoms),
                FadeOut(self.bonds),
                FadeOut(self.arc),
                FadeOut(self.angle_label),
            ],
            run_time=3.4,
            rate_func=EASE,
        )
        self.wait(2.6)

        # 第二层：完整金刚石型晶格
        self.move_camera(
            phi=66 * PI / 180,
            theta=-16 * PI / 180,
            zoom=0.84,
            added_anims=[
                FadeIn(self.lattice_cloud),
                FadeIn(self.lattice_bonds),
            ],
            run_time=3.4,
            rate_func=EASE,
        )
        self.remove(self.chain_cloud, self.chain_bonds)
        self.wait(3.0)
        self.begin_ambient_camera_rotation(rate=0.10)
        self.wait(4.4)
        self.stop_ambient_camera_rotation()
        self.wait(2.0)


# ─────────────────────── 模块自检入口 ───────────────────────
if __name__ == "__main__":
    print("tetra dirs:", TET_DIRS)
    print("tetra angle deg:", math.degrees(TET_ANGLE))
    print("morse min:", float(physics.morse_potential(R_E)), "anti at Re:", float(anti_potential(R_E)))
    a = BOND_LEN / (math.sqrt(3.0) / 4.0)
    sites = diamond_sites(a, 0.80 * a)
    print("lattice sites:", len(sites), "bonds:", len(diamond_bonds(sites, a)))
    c = int(np.argmin(np.linalg.norm(sites, axis=1)))
    d = np.linalg.norm(sites - sites[c], axis=1)
    print("center site index:", c, "first shell dist:", float(np.min(d[d > 1e-9])))
