# -*- coding: utf-8 -*-
"""
act5_rutherford.py — Act 5 · 原子内部几乎全是真空：α 粒子散射与核式模型（1911 · Rutherford）

子画面 A：真实库仑排斥散射。成束 α 粒子自左侧射入，碰撞参数 b ∈ ±0.06 … ±3.50
          （物理单位），散射角 θ = 2 arctan(k/b)，轨道一律来自 physics.coulomb_trajectory
          的真实双曲线，并按 physics.trajectory_position(xy, t, tau) 以物理时间参数化运动；
          绝大多数几乎直线穿过空旷空间，只有极小碰撞参数的粒子在原子核前大角度偏折、
          甚至接近 180° 反弹。
子画面 B：行星核式模型；随即演示经典电动力学困境——绕核加速运动的电子向外辐射电磁波纹，
          同时轨道半径不断缩小，螺旋坠向原子核，经典模型崩溃。

────────────────────────────────────────────────────────────────────────────
Soundtrack Cue（配乐情绪与节拍建议）
────────────────────────────────────────────────────────────────────────────
· 器乐音色：空旷的合成器长 pad + 极低频 sub-bass 脉冲 + 金属质感竖琴泛音；
  弦乐只在关键物理瞬间短促进入，不铺满全段。
· 情绪弧线：
  1) 0–14s「真空」：几乎无旋律，只有极稀疏的高频颗粒与低频底噪，制造“空旷 / 等待”的听感；
     紫铜管在 α 粒子束出现时极轻地铺一层不安。
  2) 14–27s「震惊」：第一条大角度反弹轨迹出现瞬间，铜管与弦乐同时炸开一个短促和弦
     （这是全片最强的一次视觉+听觉重音），随后迅速收回到空旷 pad，让散射图样独自说话。
  3) 27–48s「经典困境」：温暖而不安的钢琴单音 + 低弦持续音，情绪转为忧虑；
     波纹每圈扩散一次对应一记极轻的金属点拍，越到后段越密。
  4) 48–60s「坍缩」：所有旋律撤走，只剩一条持续下滑的弦乐泛音与 sub-bass，
     电子坠入原子核瞬间留 1.5s 纯静默，再切黑。
· 高潮卡点预估：α 粒子大角度反弹 ≈ 17.0s（建议在此处给一记全奏重音）；
  电子坠入原子核 ≈ 56.0s（建议在此处切静默）。
· 建议总长 58–66s，结尾留 1.5s 纯静默后切黑，与下一幕无缝衔接。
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
)

import physics
from common import (
    EASE,
    apply_era,
    build_hud,
    clear_updaters_recursive,
    close_to_black,
    inscription,
    make_glow_dot,
    make_stardust,
    open_from_black,
    q,
)

# ───────────────────────────── 调色（Era III）─────────────────────────────
ALPHA_GOLD = "#FFD166"   # α 粒子（光子金）
NUCLEUS = "#FF4D8D"      # 原子核（负相位品红）
ELECTRON = "#38E8FF"     # 电子（量子电光青）
RIPPLE = "#7C6CFF"       # 电磁波纹（深空紫）
FOIL = "#E5A93C"         # 金箔

SCALE = 0.62             # 画面单位 / 物理单位
K_COUL = 0.5             # 库仑强度参数 k
HALF_X = 6.45            # 可见区半宽（留出边缘淡出）
HALF_Y = 2.50            # 可见区半高
R_ATOM = 2.35            # 原子范围圆半径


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
    """Act 5 · 原子内部几乎全是真空：α 粒子散射与核式模型（1911）。"""

    def construct(self) -> None:
        apply_era(self, "III")
        plaque, bar = build_hud(
            5, "1911 · 原子内部几乎全是真空", "Rutherford Nuclear Model", "III"
        )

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
            n=q(70, 160), color="#9AA7B8", bg="#04060D",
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

        flash = Circle(radius=0.1, stroke_width=2.0, color=NUCLEUS).move_to(ORIGIN)
        flash.set_z_index(5)

        self.play(FadeIn(stardust), run_time=1.0)
        self.play(
            FadeIn(atom), FadeIn(foil), FadeIn(nucleus), FadeIn(nuc_white),
            run_time=1.6, rate_func=EASE,
        )
        self.wait(2.6)

        # ── 成束 α 粒子：真实库仑轨道 ────────────────────────────────
        b_values = [
            0.06, 0.12, 0.22, 0.35, 0.50, 0.70, 0.85,
            0.95, 1.25, 1.60, 2.00, 2.45, 2.95, 3.50,
        ]
        b_max = max(b_values)
        tau = ValueTracker(5.0)

        # 核反冲闪光：由物理时间触发——最紧的 α 粒子掠过原子核的那一瞬间
        def flash_upd(mob):
            tv = float(tau.get_value())
            p = max(0.0, 1.0 - abs(tv - 9.10) / 1.15)
            mob.set_width(0.24 + 2.0 * p)
            mob.set_stroke(opacity=0.45 * p)

        flash.add_updater(flash_upd)

        trails = VGroup()
        dots = VGroup()
        t_end = 5.0

        for i, b0 in enumerate(b_values):
            b = b0 if i % 2 == 0 else -b0
            xy, t = physics.coulomb_trajectory(
                b, k=K_COUL, x_min=-11.0, x_max=11.0, y_max=6.0,
                n_points=q(2600, 6000),
            )
            t_end = max(t_end, float(t[-1]))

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
                         j0=j0, j1=j1, op_base=op_base):
                tv = float(tau.get_value())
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
                mob.set_stroke(opacity=op_base)

            trail.add_updater(trail_upd)
            trails.add(trail)

            dot = make_glow_dot(
                [float(xy[0, 0]) * SCALE, float(xy[0, 1]) * SCALE, 0.0],
                radius=0.075, color=ALPHA_GOLD,
            )
            dot.set_z_index(4)
            bases = _capture_fill(dot)

            def dot_upd(mob, xy=xy, t=t, bases=bases):
                pos = physics.trajectory_position(xy, t, float(tau.get_value()))
                if pos is None:
                    _apply_fill(mob, bases, 0.0)
                    return
                px = float(pos[0]) * SCALE
                py = float(pos[1]) * SCALE
                mob.move_to([px, py, 0.0])
                _apply_fill(mob, bases, _edge_fade(px, py))

            dot.add_updater(dot_upd)
            dots.add(dot)

        self.add(trails, dots, flash)

        self.play(
            tau.animate.set_value(t_end),
            run_time=9.5, rate_func=linear,
        )
        self.wait(1.6)

        ins = inscription(r"\theta = 2\arctan\!\left(\frac{k}{b}\right)")
        self.play(FadeIn(ins), run_time=1.0, rate_func=EASE)
        self.wait(3.0)
        self.wait(2.4)

        clear_updaters_recursive(trails)
        clear_updaters_recursive(dots)
        flash.clear_updaters()
        self.play(
            FadeOut(trails), FadeOut(dots), FadeOut(flash),
            FadeOut(atom), FadeOut(foil), FadeOut(nucleus), FadeOut(nuc_white),
            FadeOut(stardust), FadeOut(ins),
            run_time=1.5, rate_func=EASE,
        )


    # ───────────────────── 子画面 B：行星核式模型与经典崩溃 ─────────────────────
    def scene_b_planetary(self) -> None:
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
            FadeIn(nucleus), FadeIn(nuc_white), FadeIn(orbits), FadeIn(e_dots),
            run_time=2.0, rate_func=EASE,
        )
        self.wait(1.0)
        self.play(phase.animate.set_value(2 * PI), run_time=5.0, rate_func=linear)
        self.wait(2.4)

        ins_a = inscription(r"a = \frac{v^{2}}{r}")
        self.play(FadeIn(ins_a), run_time=1.0, rate_func=EASE)
        self.wait(2.6)

        # ── 经典电动力学困境：外层轨道消失，内层电子辐射并螺旋坠向原子核 ──
        self.play(
            FadeOut(orbits[1]), FadeOut(orbits[2]),
            FadeOut(e_dots[1]), FadeOut(e_dots[2]),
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

        ins_b = inscription(r"P \propto a^{2}")
        self.add(spiral, ripples)
        # 先收走上一行铭文，再放下一行，避免两行公式叠字
        self.play(FadeOut(ins_a), run_time=0.6, rate_func=EASE)
        self.play(
            theta.animate.set_value(TH_END),
            FadeIn(ins_b),
            run_time=10.0, rate_func=linear,
        )
        self.wait(0.6)

        # ── 坠入原子核：闪光后留白凝视 ─────────────────────────────
        fin = ValueTracker(0.0)
        final = Circle(radius=0.1, stroke_width=2.4, color=ELECTRON).move_to(ORIGIN)
        final.set_z_index(8)

        def fin_upd(mob):
            p = float(fin.get_value())
            mob.set_width(0.3 + 3.4 * p)
            mob.set_stroke(opacity=0.7 * (1.0 - p))

        final.add_updater(fin_upd)
        self.add(final)

        self.play(
            FadeOut(e_dots[0]), FadeOut(spiral),
            FadeOut(ripples), FadeOut(orbits[0]),
            fin.animate.set_value(1.0),
            run_time=1.4, rate_func=EASE,
        )
        self.wait(3.0)

        clear_updaters_recursive(ripples)
        clear_updaters_recursive(spiral)
        clear_updaters_recursive(e_dots)
        final.clear_updaters()
        self.play(
            FadeOut(final), FadeOut(nucleus), FadeOut(nuc_white), FadeOut(ins_b),
            run_time=1.2, rate_func=EASE,
        )
        self.wait(0.6)

