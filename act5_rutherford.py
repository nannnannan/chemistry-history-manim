# -*- coding: utf-8 -*-
"""
act5_rutherford.py — Act 5 · 原子内部几乎全是真空：α 粒子散射与核式模型（1911 · Rutherford）  [V3]

时代换肤：Era III（极夜深空黑）→ **Era II（深靛蓝 · 经典精密钢蓝）**，让「精密冷银 + 黄铜金」
覆盖 1911 年；原子核用暖朱红点缀，α 粒子保持黄铜金，经典轨道改精密钢蓝。

子画面 A：真实库仑排斥散射。成束 α 粒子自左侧射入，碰撞参数 b ∈ ±0.06 … ±3.50
          （物理单位），散射角 θ = 2 arctan(k/b)，轨道一律来自 physics.coulomb_trajectory
          的真实双曲线，并按 physics.trajectory_position(xy, t, tau) 以物理时间参数化运动；
          绝大多数几乎直线穿过空旷空间，只有极小碰撞参数的粒子在原子核前大角度偏折、
          甚至接近 180° 反弹。
          V3：束流改为「连续流」而非齐射（每颗粒子错开发射时刻），最紧的一颗在 τ=9.043
          擦核而过 —— 该时刻由物理量算出（最近点），不再用手调常数。
子画面 B：行星核式模型；随即演示经典电动力学困境——绕核加速运动的电子向外辐射电磁波纹，
          同时轨道半径不断缩小，螺旋坠向原子核，经典模型崩溃。
          V3：坠核瞬间加「朱红警示环向心坍缩 + 经典物理危机印章」。

V3 爆点（时间码已按新实现重算，配乐以此为准）
  · 金箔宏观 → 原子核尺度缩放穿刺   ≈ 00:03.4
  · α 粒子撞核大角度反弹（冲击闪光） ≈ 00:08.4   ← cue: sub + stamp + crack
  · 散射角读数定格 166.3°           ≈ 00:08.4
  · 经典电子螺旋坠核（红色警报坍缩） ≈ 00:50.6   ← cue: riser + sub + stamp
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    UP,
    AnimationGroup,
    Circle,
    Dot,
    Ellipse,
    FadeIn,
    FadeOut,
    Line,
    Scene,
    VGroup,
    ValueTracker,
    VMobject,
    linear,
    rate_functions,
)

import physics
from common import (
    EASE,
    apply_era,
    build_hud,
    clear_updaters_recursive,
    close_to_black,
    cue,
    en_text,
    inscription,
    make_glow_dot,
    make_stardust,
    open_from_black,
    q,
)
from vfx import (
    STAMP_AMBER,
    STAMP_RED,
    camera_shake,
    collapse,
    debris,
    flash,
    make_counter,
    make_lens,
    make_stamp,
    pulse_rings,
    roll_counter,
    zoom_through,
)

# ───────────────────────────── 调色（Era II · 经典精密钢蓝）─────────────────────────────
ALPHA_GOLD = "#E5A93C"   # α 粒子（黄铜金）
NUCLEUS = "#FF7A45"      # 原子核（暖朱红点缀）
ELECTRON = "#4FA3D1"     # 电子 / 经典轨道（精密钢蓝）
RIPPLE = "#5BC0BE"       # 电磁波纹（元素青）
FOIL = "#C7D6E8"         # 金箔（冷银）
ACCENT = "#C7D6E8"       # Era II 强调色（精密冷银）
BG = "#090F1A"           # Era II 背景（深靛蓝）

SCALE = 0.62             # 画面单位 / 物理单位
K_COUL = 0.5             # 库仑强度参数 k
HALF_X = 6.55            # 可见区半宽（≤ SAFE_X 6.65，留出边缘淡出）
HALF_Y = 2.60            # 可见区半高（≤ STAGE_BOTTOM 2.65）
R_ATOM = 2.35            # 原子范围圆半径

B_VALUES = [0.06, 0.12, 0.22, 0.35, 0.50, 0.70, 0.85,
            0.95, 1.25, 1.60, 2.00, 2.45, 2.95, 3.50]
T0_SPREAD = 1.60         # 束流不是齐射：发射时刻错开（物理单位时间）


def _capture_fill(mob) -> list:
    """记录对象树中每个成员的填充不透明度（用于安全地整体淡入淡出）。"""
    return [m.fill_opacity for m in mob.get_family() if hasattr(m, "fill_opacity")]


def _apply_fill(mob, bases, alpha: float) -> None:
    """按记录的基准不透明度整体缩放光晕层次。

    注意：ManimCE 0.22 的 Cairo 渲染器直接读取预计算的 fill_rgbas 数组，
    单纯改写 fill_opacity 属性不会生效，必须走 set_fill(..., family=False)。
    family=False 保证每个光晕层保留自己的基准不透明度，不会被压平成同一层。
    """
    i = 0
    for m in mob.get_family():
        if hasattr(m, "fill_opacity"):
            m.set_fill(opacity=bases[i] * alpha, family=False)
            i += 1


def _edge_fade(px: float, py: float, band: float = 0.32) -> float:
    """粒子接近画面边缘时平滑淡出。"""
    fx = min(max((HALF_X - abs(px)) / band, 0.0), 1.0)
    fy = min(max((HALF_Y - abs(py)) / band, 0.0), 1.0)
    return float(min(fx, fy))


class RutherfordScattering(Scene):
    """Act 5 · 原子内部几乎全是真空：α 粒子散射与核式模型（1911 · Era II）。"""

    def construct(self) -> None:
        apply_era(self, "II")
        plaque, bar = build_hud(
            5, "1911 · 原子内部几乎全是真空", "Rutherford Nuclear Model", "II"
        )

        self.plaque = plaque
        self.bar = bar
        open_from_black(
            self,
            FadeIn(plaque, shift=DOWN * 0.12),
            FadeIn(bar),
            run_time=0.8,
        )

        self.scene_a_scattering()
        self.scene_b_planetary()

        close_to_black(self, FadeOut(plaque), FadeOut(bar), run_time=0.9)


    # ───────────────────── 子画面 A：α 粒子库仑散射 ─────────────────────
    def scene_a_scattering(self) -> None:
        stardust = make_stardust(
            n=q(70, 160), color="#9AA7B8", bg=BG,
            size_px=1.6, strength=(0.08, 0.34),
        )
        atom = Circle(radius=R_ATOM, stroke_width=1.2, color=ELECTRON)
        atom.set_stroke(opacity=0.14)
        foil = Line([0.0, -R_ATOM, 0.0], [0.0, R_ATOM, 0.0], stroke_width=1.4, color=FOIL)
        foil.set_stroke(opacity=0.26)

        nucleus = make_glow_dot(ORIGIN, radius=0.055, color=NUCLEUS)
        nuc_white = Dot(ORIGIN, radius=0.018, color="#FFFFFF", fill_opacity=0.92, stroke_width=0)
        nucleus.set_z_index(6)
        nuc_white.set_z_index(7)

        nuc_flash = Circle(radius=0.1, stroke_width=2.0, color=NUCLEUS).move_to(ORIGIN)
        nuc_flash.set_z_index(5)

        self.play(FadeIn(stardust), run_time=1.0)
        self.play(
            FadeIn(atom), FadeIn(foil), FadeIn(nucleus), FadeIn(nuc_white),
            run_time=1.6, rate_func=EASE,
        )

        # ── V3：金箔宏观 → 原子核尺度（高速缩放穿刺）──
        # 原本这里是 2.6 s 纯静止 wait；现在用一次缩放穿刺 + 抵达脉冲填满。
        macro = VGroup()
        for i in range(5):
            yy = -0.42 + i * 0.21
            macro.add(
                Line([-7.2, yy, 0.0], [7.2, yy, 0.0],
                     stroke_width=2.6, color=FOIL).set_opacity(0.40)
            )
        macro.set_z_index(1)
        self.add(macro)
        keep = (stardust, atom, foil, nucleus, nuc_white)
        saved = [m.copy() for m in keep]
        self.play(
            FadeIn(macro),
            *zoom_through(
                self, center=ORIGIN, factor=4.5, run_time=0.95,
                color=ACCENT, peak=0.55, exclude=(self.plaque, self.bar),
            ),
            run_time=0.95,
        )
        for m, sv in zip(keep, saved):
            m.become(sv)
        self.remove(macro)
        self.play(
            pulse_rings(ORIGIN, color=NUCLEUS, n=2, r0=0.12, r1=0.95, run_time=0.55),
            run_time=0.55,
        )

        # ── 成束 α 粒子：真实库仑轨道（束流错开发射）──
        b_values = B_VALUES
        b_max = max(b_values)
        tau = ValueTracker(5.0)

        trails = VGroup()
        dots = VGroup()
        t_end = 5.0
        hit_point = None
        tau_hit = None

        for i, b0 in enumerate(b_values):
            b = b0 if i % 2 == 0 else -b0
            xy, t = physics.coulomb_trajectory(
                b, k=K_COUL, x_min=-11.0, x_max=11.0, y_max=6.0,
                n_points=q(2600, 6000),
            )
            t0 = T0_SPREAD * (i / max(len(b_values) - 1, 1))
            t_end = max(t_end, float(t[-1]) + t0)

            # 弧长均匀重采样：保证近核拐点被充分采样，同时控制绘制点数
            seg = np.hypot(np.diff(xy[:, 0]), np.diff(xy[:, 1]))
            s = np.concatenate([[0.0], np.cumsum(seg)])
            m = q(420, 900)
            s_new = np.linspace(0.0, float(s[-1]), m)
            sx = np.interp(s_new, s, xy[:, 0]) * SCALE
            sy = np.interp(s_new, s, xy[:, 1]) * SCALE

            inside = (np.abs(sx) <= HALF_X) & (np.abs(sy) <= HALF_Y)
            j0 = int(np.argmax(inside))
            j1 = j0
            while j1 + 1 < len(inside) and inside[j1 + 1]:
                j1 += 1

            op = 0.50 - 0.34 * (b0 - b_values[0]) / (b_max - b_values[0])
            trail = VMobject().set_points_as_corners(
                np.column_stack([sx[j0:j1 + 1], sy[j0:j1 + 1],
                                 np.zeros(j1 - j0 + 1)])
            )
            trail.set_stroke(color=ALPHA_GOLD, width=1.5 + 1.1 * op, opacity=op)
            op_base = op

            def trail_upd(mob, t=t, s=s, s_new=s_new, sx=sx, sy=sy,
                         j0=j0, j1=j1, op_base=op_base, t0=t0):
                tv = float(tau.get_value()) - t0
                if tv < 0.0:
                    mob.set_stroke(opacity=0.0)
                    return
                i_now = len(t) - 1 if tv > t[-1] else int(np.searchsorted(t, tv))
                s_now = float(s[i_now])
                if s_now <= s_new[j0]:
                    mob.set_stroke(opacity=0.0)
                    return
                j = int(np.searchsorted(s_new, s_now))
                j = max(j, j0)
                j = min(j, j1)
                mob.set_points_as_corners(
                    np.column_stack([sx[j0:j + 1], sy[j0:j + 1],
                                     np.zeros(j - j0 + 1)])
                )
                # 边缘淡出：轨迹不再被硬裁断，而是随头部落入边缘带而整体衰减
                mob.set_stroke(
                    opacity=op_base * (0.12 + 0.88 * _edge_fade(float(sx[j]), float(sy[j])))
                )

            trail.add_updater(trail_upd)
            trails.add(trail)

            dot = make_glow_dot(
                [float(xy[0, 0]) * SCALE, float(xy[0, 1]) * SCALE, 0.0],
                radius=0.075, color=ALPHA_GOLD,
            )
            dot.set_z_index(4)
            bases = _capture_fill(dot)

            def dot_upd(mob, xy=xy, t=t, bases=bases, t0=t0):
                pos = physics.trajectory_position(xy, t, float(tau.get_value()) - t0)
                if pos is None:
                    _apply_fill(mob, bases, 0.0)
                    return
                px = float(pos[0]) * SCALE
                py = float(pos[1]) * SCALE
                mob.move_to([px, py, 0.0])
                _apply_fill(mob, bases, _edge_fade(px, py))

            dot.add_updater(dot_upd)
            dots.add(dot)

            # 最紧的一颗：记录真实最近点与对应 τ（撞核闪光由物理量触发）
            if i == 0:
                rr = np.hypot(xy[:, 0], xy[:, 1])
                k_hit = int(np.argmin(rr))
                tau_hit = float(t[k_hit])
                hit_point = np.array(
                    [float(xy[k_hit, 0]) * SCALE, float(xy[k_hit, 1]) * SCALE, 0.0]
                )

        # 核反冲闪光：由物理时间触发——最紧的 α 粒子掠过原子核的那一瞬间
        tau_hit = float(tau_hit if tau_hit is not None else 9.043)

        def flash_upd(mob):
            tv = float(tau.get_value())
            p = max(0.0, 1.0 - abs(tv - tau_hit) / 1.15)
            mob.set_width(0.24 + 2.0 * p)
            mob.set_stroke(opacity=0.45 * p)

        nuc_flash.add_updater(flash_upd)

        self.add(trails, dots, nuc_flash)

        # ── V3：散射角读数（局部放大镜 + 数值滚动）──
        theta_max = float(np.degrees(physics.coulomb_scattering_angle(b_values[0], K_COUL)))
        lens_src = VGroup(
            nucleus.copy(),
            make_glow_dot(hit_point, radius=0.05, color=ALPHA_GOLD, halos=2),
        )
        lens_src.scale(0.44 / max(float(lens_src.width), 1e-6))
        lens = make_lens(
            lens_src, center=[3.52, 1.38, 0.0], radius=0.95, scale=2.4, color=ACCENT
        )
        counter = make_counter(0.0, decimals=1, font_size=30, color=ACCENT, unit="°")
        counter.move_to([5.42, 0.18, 0.0])
        theta_lab = en_text("SCATTERING ANGLE", font_size=13, color="#9AA7B8")
        theta_lab.move_to([5.42, -0.42, 0.0])

        # ── V3：把 9.5 s 的 τ 推进拆成「逼近 → 撞核爆点 → 余波」三段 ──
        run_a = 9.5 * (tau_hit - 5.0) / max(t_end - 5.0, 1e-6)
        run_b = 9.5 - run_a
        # 读数面板先单独淡入：数值滚动会重建 DecimalNumber 的对象树，
        # 与同帧的 FadeIn 叠加会破坏 Transform 的 family 对齐（Manim 内部 zip 报错）。
        self.play(
            FadeIn(lens), FadeIn(counter), FadeIn(theta_lab),
            run_time=0.5, rate_func=EASE,
        )
        self.play(
            tau.animate.set_value(tau_hit),
            roll_counter(counter, 0.0, theta_max, run_time=run_a),
            run_time=run_a,
        )

        # ── 爆点 2：α 粒子撞核大角度反弹（冲击闪光 + 朱红印章）──
        stamp = make_stamp(
            "α 大角度反弹", sub="SCATTERING  166 DEG", color=STAMP_RED, font_size=30
        )
        stamp.move_to([-4.25, -1.80, 0.0])   # 旋转后的左下角不得越过 y = -2.65 保留线
        burst = AnimationGroup(
            FadeIn(stamp, scale=2.0, rate_func=rate_functions.ease_out_back, run_time=0.42),
            pulse_rings(ORIGIN, color=STAMP_RED, n=3, r0=0.22, r1=2.15, run_time=0.80),
            camera_shake(self, amp=0.03, run_time=0.36, seed=17),
            flash(self, color=STAMP_AMBER, peak=0.12, run_time=0.45),
            debris(ORIGIN, n=14, color=ALPHA_GOLD, speed=2.6, run_time=0.70,
                   size=0.030, scene=self, sound="crack"),
            run_time=0.85,
        )
        cue(self, "sub", dt=0.0)
        cue(self, "stamp", dt=0.0)
        self.play(burst)

        self.play(tau.animate.set_value(t_end), run_time=run_b, rate_func=linear)

        # 读数与放大镜退场（原本这里是 1.6 s 静止 wait）
        self.play(
            FadeOut(lens), FadeOut(counter), FadeOut(theta_lab),
            run_time=0.5, rate_func=EASE,
        )

        ins = inscription(r"\theta = 2\arctan\!\left(\frac{k}{b}\right)", font_size=14)
        self.play(FadeIn(ins), FadeOut(stamp), run_time=1.0, rate_func=EASE)
        self.wait(2.8)
        self.wait(1.8)

        clear_updaters_recursive(trails)
        clear_updaters_recursive(dots)
        nuc_flash.clear_updaters()
        self.play(
            FadeOut(trails), FadeOut(dots), FadeOut(nuc_flash),
            FadeOut(atom), FadeOut(foil), FadeOut(nucleus), FadeOut(nuc_white),
            FadeOut(stardust), FadeOut(ins),
            run_time=1.5, rate_func=EASE,
        )


    # ───────────────────── 子画面 B：行星核式模型与经典崩溃 ─────────────────────
    def scene_b_planetary(self) -> None:
        stardust = make_stardust(
            n=q(60, 140), color="#9AA7B8", bg=BG,
            size_px=1.5, strength=(0.05, 0.24),
        )
        nucleus = make_glow_dot(ORIGIN, radius=0.060, color=NUCLEUS)
        nuc_white = Dot(ORIGIN, radius=0.020, color="#FFFFFF", fill_opacity=0.92, stroke_width=0)
        nucleus.set_z_index(6)
        nuc_white.set_z_index(7)

        phase = ValueTracker(0.0)
        orbits = VGroup()
        e_dots = VGroup()
        specs = [
            (1.35, 1.35, 0.0, 1.55),     # 内层圆轨道（后转为螺旋）
            (2.30, 1.50, -35.0, 1.05),   # 中层椭圆轨道
            (2.80, 1.65, 62.0, 0.72),    # 外层椭圆轨道
        ]
        for a, b, alpha_deg, omega in specs:
            el = Ellipse(width=2 * a, height=2 * b, stroke_width=1.2, color=ELECTRON)
            el.set_stroke(opacity=0.24)
            el.rotate(alpha_deg * PI / 180.0)
            orbits.add(el)

            e = make_glow_dot(ORIGIN, radius=0.070, color=ELECTRON)
            e.set_z_index(4)

            def upd(mob, a=a, b=b, ad=alpha_deg * PI / 180.0, om=omega):
                t = float(phase.get_value())
                x = a * np.cos(om * t)
                y = b * np.sin(om * t)
                ca, sa = np.cos(ad), np.sin(ad)
                mob.move_to([ca * x - sa * y, sa * x + ca * y, 0.0])

            e.add_updater(upd)
            e_dots.add(e)

        self.play(
            FadeIn(stardust),
            FadeIn(nucleus), FadeIn(nuc_white), FadeIn(orbits), FadeIn(e_dots),
            run_time=2.0, rate_func=EASE,
        )
        self.wait(1.0)
        self.play(phase.animate.set_value(2 * PI), run_time=5.0, rate_func=linear)
        self.wait(2.4)

        ins_a = inscription(r"a = \frac{v^{2}}{r}", font_size=15)
        self.play(FadeIn(ins_a), run_time=1.0, rate_func=EASE)
        self.wait(2.6)

        # ── 经典电动力学困境：外层轨道消失，内层电子辐射并螺旋坠向原子核 ──
        self.play(
            FadeOut(orbits[1]), FadeOut(orbits[2]),
            FadeOut(e_dots[1]), FadeOut(e_dots[2]),
            FadeOut(stardust),
            run_time=1.2, rate_func=EASE,
        )

        R0 = 1.35
        LAM = 0.149
        TH0 = 2.0 * PI
        TH_END = TH0 + 6.0 * PI
        n_pts = q(760, 1500)
        th_arr = np.linspace(TH0, TH_END, n_pts)
        r_arr = R0 * np.exp(-LAM * (th_arr - TH0))
        spiral_pts = np.column_stack(
            [r_arr * np.cos(th_arr), r_arr * np.sin(th_arr), np.zeros(n_pts)]
        )

        spiral = VMobject().set_points_as_corners(spiral_pts)
        spiral.set_stroke(color=ELECTRON, width=1.8, opacity=0.55)
        spiral.set_z_index(3)

        theta = ValueTracker(TH0)

        def spiral_upd(mob):
            th = float(theta.get_value())
            idx = int((th - TH0) / (TH_END - TH0) * (n_pts - 1))
            idx = max(1, min(idx, n_pts - 1))
            mob.set_points_as_corners(spiral_pts[: idx + 1])

        spiral.add_updater(spiral_upd)

        # 接管内层电子：轨道半径按 r = R0 exp(-lambda theta) 螺旋收缩
        e_dots[0].clear_updaters()

        def electron_upd(mob):
            th = float(theta.get_value())
            r = R0 * np.exp(-LAM * (th - TH0))
            mob.move_to([r * np.cos(th), r * np.sin(th), 0.0])

        e_dots[0].add_updater(electron_upd)

        # 电磁波纹：自电子发射位置向外扩散的一圈圈同心圆
        RIPPLE_N = 6
        RIPPLE_DTH = 0.34
        ripples = VGroup()
        for i in range(RIPPLE_N):
            c = Circle(radius=0.2, stroke_width=1.6, color=RIPPLE)
            c.set_stroke(opacity=0.0)
            c.set_z_index(2)

            def rip_upd(mob, i=i):
                th = float(theta.get_value())
                th_emit = RIPPLE_DTH * float(np.floor((th - i * RIPPLE_DTH) / RIPPLE_DTH))
                age = th - th_emit
                r_em = R0 * np.exp(-LAM * (th_emit - TH0))
                mob.move_to([r_em * np.cos(th_emit), r_em * np.sin(th_emit), 0.0])
                mob.set_width(2.0 * (0.06 + 0.60 * min(age, 2.2)))
                mob.set_stroke(opacity=0.40 * max(0.0, 1.0 - age / 1.9))

            c.add_updater(rip_upd)
            ripples.add(c)

        ins_b = inscription(r"P \propto a^{2}", font_size=16)
        self.add(spiral, ripples)
        # 先收走上一行铭文，再放下一行，避免两行公式叠字
        self.play(FadeOut(ins_a), run_time=0.6, rate_func=EASE)
        self.play(
            theta.animate.set_value(TH_END),
            FadeIn(ins_b),
            run_time=10.0, rate_func=linear,
        )
        self.wait(0.6)

        # ── 坠入原子核：朱红警示环向心坍缩 + 经典物理危机印章 ──
        crisis = Circle(radius=1.85, stroke_width=3.0, color=STAMP_RED).move_to(ORIGIN)
        crisis.set_z_index(7)

        fin = ValueTracker(0.0)
        final = Circle(radius=0.1, stroke_width=2.4, color=ELECTRON).move_to(ORIGIN)
        final.set_z_index(8)

        def fin_upd(mob):
            p = float(fin.get_value())
            mob.set_width(0.30 + 1.10 * p)
            mob.set_stroke(opacity=0.7 * (1.0 - p))

        final.add_updater(fin_upd)
        self.add(final, crisis)

        cue(self, "sub", dt=0.92)
        self.play(
            FadeIn(crisis),
            collapse(
                [crisis], center=ORIGIN, run_time=0.95, scale=0.027,
                scene=self, sound="riser",
            ),
            FadeOut(e_dots[0]), FadeOut(spiral),
            FadeOut(ripples), FadeOut(orbits[0]),
            fin.animate.set_value(1.0),
            run_time=0.95,
        )

        crisis_stamp = make_stamp(
            "经典物理危机", sub="CLASSICAL PHYSICS CRISIS", color=STAMP_RED, font_size=30
        )
        crisis_stamp.move_to([0.10, 1.62, 0.0])
        burst2 = AnimationGroup(
            FadeIn(crisis_stamp, scale=2.2, rate_func=rate_functions.ease_out_back, run_time=0.44),
            pulse_rings(ORIGIN, color=STAMP_RED, n=3, r0=0.20, r1=1.90, run_time=0.72),
            camera_shake(self, amp=0.05, run_time=0.34, seed=23),
            flash(self, color=STAMP_RED, peak=0.40, run_time=0.42),
            run_time=0.72,
        )
        cue(self, "stamp", dt=0.0)
        self.play(burst2)
        self.wait(2.8)

        clear_updaters_recursive(ripples)
        clear_updaters_recursive(spiral)
        clear_updaters_recursive(e_dots)
        final.clear_updaters()
        self.play(
            FadeOut(final), FadeOut(nucleus), FadeOut(nuc_white), FadeOut(ins_b),
            FadeOut(crisis_stamp), FadeOut(crisis),
            run_time=1.2, rate_func=EASE,
        )
        self.wait(0.6)
