# -*- coding: utf-8 -*-
"""
act7_schrodinger.py — Act 7 · 波函数与概率电子云
（1926 · Standing Waves & Schrödinger Orbitals）

两个独立场景类（2D / 3D 严格分离）：
  - DeBroglieRadial  [2D Scene]        玻尔圆轨 → 德布罗意驻波圆环 → Ĥψ = Eψ → 真实径向概率密度
  - Orbitals3D       [3D ThreeDScene]  蒙特卡洛拒绝采样的真实氢原子概率点云：1s → 2p_z → 3d_z²

────────────────────────────────────────────────────────────────────────
Soundtrack Cue（配乐情绪与节拍建议）
────────────────────────────────────────────────────────────────────────
器乐音色：
  · 底色：低音弦乐（cello / contrabass）长持续音 + 玻璃质感合成器 pad（低通、慢起音）
  · 点状音型：竖琴与钢片琴（celesta）做“量子化”的离散音高，呼应分立能级与驻波整数条件
  · 7B 进入后：加入温暖的弦乐群（viola / violin 分部）与极轻的低频脉冲，支撑 3D 环绕的悬浮感
情绪弧线：
  · 7A 0–7s：经典轨道的最后回响（克制、略带挽歌感）
  · 7A 7–11s：非整数驻波（n = 2.5）首尾错开 —— 轻微不安、悬置
  · 7A 11–23s：整数驻波共振（n = 3 / 4 / 5，每次闭合都是一个干净的“解决”音），由不安转为顿悟
  · 7A 23–27s：经典轨迹消融为 Ĥψ = Eψ —— 静场、换根音
  · 7A 27–40s：1s / 2s / 2p 三条径向概率密度曲线依次浮现 —— 庄重、学术感，7A 情绪顶点
  · 7B 0–7s：弥散点云凝聚为 1s 球对称云 —— 安宁、悬浮
  · 7B 7–21s：1s → 2p_z 双瓣（正负相位对峙的张力）→ 3d_z² 环腰哑铃（丰盈展开，7B 顶点）
  · 7B 21–28s：回环到 1s —— 释然，为 Act 8 的两个 1s 电子云做铺垫
高潮卡点（实际时间轴，秒）：
  · 7A ≈  7.0s  n = 2.5 驻波成形、首尾错开 —— 配乐留白 / 悬置和弦
  · 7A ≈ 11.2s  n = 3 驻波闭合 —— 第一个“解决”音（竖琴琶音）
  · 7A ≈ 15.5s  n = 4 闭合 —— 第二个解决音
  · 7A ≈ 19.8s  n = 5 闭合 —— 第三个解决音，随后全乐队收束
  · 7A ≈ 25.0s  Ĥψ = Eψ 浮现 —— 低音弦乐换根音
  · 7A ≈ 29.4s  1s 径向概率曲线完成 —— 钢片琴单音
  · 7A ≈ 35.6s  1s / 2s / 2p 三条曲线同框 —— 7A 情绪顶点
  · 7A ≈ 40.7s  淡出到黑
  · 7B ≈  1.2s  弥散概率云开始凝聚 —— 弦乐群进入
  · 7B ≈  4.0s  1s 球对称云成形 —— 第一个稳定和弦
  · 7B ≈ 10.8s  2p_z 双瓣成形 —— 张力上升（正负相位对峙）
  · 7B ≈ 17.6s  3d_z² 环腰哑铃成形 —— 7B 情绪顶点
  · 7B ≈ 24.2s  回环到 1s —— 释然
  · 7B ≈ 27.7s  淡出到黑
────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations

import numpy as np
from manim import (
    DEGREES,
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    TAU,
    UP,
    Axes,
    Circle,
    Create,
    DashedLine,
    DecimalNumber,
    FadeIn,
    FadeOut,
    Group,
    MathTex,
    Scene,
    ThreeDScene,
    Transform,
    ValueTracker,
    VGroup,
    VMobject,
    always_redraw,
    linear,
)

import physics
from common import (
    EASE,
    ERA_PALETTES,
    TEXT_SUB,
    apply_era,
    build_hud,
    clear_updaters_recursive,
    close_to_black,
    en_text,
    fit_cloud,
    fit_cloud_to_frame,
    inscription,
    lock_hud,
    lock_only,
    make_glow_cloud,
    make_glow_dot,
    make_soft_blob,
    make_stardust,
    mix_colors,
    open_from_black,
    project_xy,
    q,
    safe_report,
)

ACT_INDEX = 7
ZH_TITLE = "1926 · 波函数与概率电子云"
EN_SUBTITLE = "Schrödinger Wavefunction"


# ════════════════════════════════════════════════════════════════════
# 7A · 德布罗意驻波与径向概率密度（2D）
# ════════════════════════════════════════════════════════════════════
class DeBroglieRadial(Scene):
    """玻尔圆轨 → 德布罗意驻波圆环（2πr = nλ）→ Ĥψ = Eψ → 氢原子径向概率密度 P_nl(r)。"""

    def construct(self) -> None:
        apply_era(self, "III")
        palette = ERA_PALETTES["III"]
        accent, negative, violet, gold = (
            palette["accent"],
            palette["aux"][0],
            palette["aux"][1],
            palette["aux"][2],
        )
        plaque, bar = build_hud(ACT_INDEX, ZH_TITLE, EN_SUBTITLE, "III")
        stardust = make_stardust(n=q(80, 180), bg=palette["bg"])
        self.add(stardust)

        # ── 1. 玻尔圆轨：原子核 + 圆轨道 + 绕行电子 ─────────────────────────
        center = np.array([0.0, -0.20, 0.0])
        radius = 1.85
        nucleus = make_glow_dot(center, radius=0.06, color=gold)
        orbit = Circle(radius=radius, color=TEXT_SUB, stroke_width=1.6).move_to(center)
        orbit.set_stroke(opacity=0.55)
        electron = make_glow_dot(center + radius * RIGHT, radius=0.055, color=accent)

        phase = ValueTracker(0.0)

        def electron_updater(mob) -> None:
            theta = phase.get_value()
            mob.move_to(center + radius * np.array([np.cos(theta), np.sin(theta), 0.0]))

        electron.add_updater(electron_updater)

        ins_wave = inscription(r"2\pi r = n\lambda")

        open_from_black(self, FadeIn(plaque), FadeIn(bar), run_time=0.8)
        self.play(FadeIn(nucleus), Create(orbit), FadeIn(electron), run_time=1.2)
        self.play(phase.animate.set_value(TAU), run_time=2.4, rate_func=linear)
        self.wait(0.4)

        # ── 2. 圆轨化作驻波圆环：非整数相消 vs 整数共振 ─────────────────────
        waves = ValueTracker(0.0)
        pulse = ValueTracker(0.0)
        n_points = q(360, 720)

        def ring_builder() -> VMobject:
            w = waves.get_value()
            pts = physics.standing_wave_ring(radius, w, amplitude=0.20, n_points=n_points)
            ring = VMobject()
            ring.set_points_as_corners(pts + center)
            mismatch = abs(w - round(w))
            color = mix_colors(accent, negative, min(1.0, mismatch * 2.2))
            ring.set_stroke(color, width=2.4 + 2.2 * pulse.get_value())
            return ring

        ring = always_redraw(ring_builder)

        n_prefix = en_text("n =", font_size=18, color=TEXT_SUB)
        n_value = DecimalNumber(0.0, num_decimal_places=1, font_size=30, color=accent)
        n_value.add_updater(lambda m: m.set_value(waves.get_value()))
        readout = VGroup(n_prefix, n_value).arrange(RIGHT, buff=0.14)
        readout.move_to(center + RIGHT * (radius + 1.05))

        self.play(FadeOut(orbit), FadeOut(electron), waves.animate.set_value(2.5), run_time=2.2)
        self.add(ring)
        self.play(FadeIn(readout), FadeIn(ins_wave), run_time=0.9)
        self.wait(1.8)

        for target in (3.0, 4.0, 5.0):
            self.play(waves.animate.set_value(target), run_time=1.5)
            self.play(pulse.animate.set_value(1.0), run_time=0.45, rate_func=EASE)
            self.play(pulse.animate.set_value(0.0), run_time=0.55, rate_func=EASE)
            self.wait(1.8)

        # ── 3. 经典轨迹消融为 Ĥψ = Eψ ─────────────────────────────────────
        ins_schrodinger = inscription(r"\hat{H}\psi = E\psi")
        psi_glow = make_soft_blob(center, radius=1.9, color=violet, peak_opacity=0.30)
        electron.clear_updaters()
        n_value.clear_updaters()
        ring.clear_updaters()
        self.play(
            FadeOut(ring),
            FadeOut(readout),
            FadeOut(nucleus),
            FadeOut(ins_wave),
            run_time=1.0,
        )
        self.remove(ring)
        self.play(
            FadeIn(ins_schrodinger, shift=UP * 0.12),
            FadeIn(psi_glow),
            run_time=1.4,
        )
        self.wait(1.8)

        # ── 4. 氢原子真实径向概率密度 P_nl(r) = r²|R_nl(r)|² ────────────────
        axes = Axes(
            x_range=[0, 14, 2],
            y_range=[0, 0.6, 0.1],
            x_length=9.4,
            y_length=3.5,
            axis_config={"color": "#4E627A", "include_tip": False, "stroke_width": 1.4},
            tips=False,
        )
        axes.move_to(np.array([0.0, -0.30, 0.0]))
        x_label = MathTex(r"r / a_0", font_size=24, color=TEXT_SUB)
        x_label.next_to(axes.x_axis.get_end(), DOWN, buff=0.18)
        y_label = en_text("P(r)", font_size=15, color=TEXT_SUB)
        y_label.next_to(axes.y_axis.get_end(), RIGHT, buff=0.16)

        specs = (
            (1, 0, accent, "1s", 1.0, 0.565),
            (2, 0, gold, "2s", 5.2, 0.215),
            (2, 1, negative, "2p", 4.0, 0.225),
        )
        curves = VGroup()
        curve_labels = VGroup()
        for n, l, color, name, peak_r, peak_y in specs:
            curve = axes.plot(
                lambda r, n=n, l=l: physics.radial_probability(n, l, r),
                x_range=[0.0, 14.0],
                color=color,
                stroke_width=2.8,
            )
            label = en_text(name, font_size=16, color=color)
            label.move_to(axes.c2p(peak_r, peak_y))
            curves.add(curve)
            curve_labels.add(label)

        node_line = DashedLine(
            axes.c2p(2.0, 0.0),
            axes.c2p(2.0, 0.13),
            color=gold,
            stroke_width=1.6,
            dash_length=0.06,
        )
        node_label = en_text("node", font_size=14, color=gold)
        node_label.next_to(node_line, UP, buff=0.08)

        ins_radial = inscription(r"P_{nl}(r) = r^2\left|R_{nl}(r)\right|^2")

        self.play(
            Create(axes),
            FadeIn(x_label),
            FadeIn(y_label),
            FadeOut(ins_schrodinger),
            FadeOut(psi_glow),
            run_time=1.2,
        )
        self.play(Create(curves[0]), FadeIn(curve_labels[0]), FadeIn(ins_radial), run_time=1.4)
        self.wait(1.2)
        self.play(Create(curves[1]), FadeIn(curve_labels[1]), run_time=1.4)
        self.play(Create(node_line), FadeIn(node_label), run_time=0.8)
        self.wait(1.4)
        self.play(Create(curves[2]), FadeIn(curve_labels[2]), run_time=1.4)
        self.wait(1.2)
        self.wait(2.6)

        problems = safe_report(plaque, bar, ins_radial, axes, x_label, y_label, curve_labels, node_label)
        print("SAFE 7A:", problems)

        clear_updaters_recursive(VGroup(curves, axes, curve_labels))
        close_to_black(
            self,
            FadeOut(
                Group(
                    plaque,
                    bar,
                    stardust,
                    axes,
                    x_label,
                    y_label,
                    curves,
                    curve_labels,
                    node_line,
                    node_label,
                    ins_radial,
                )
            ),
            run_time=0.9,
        )


# ════════════════════════════════════════════════════════════════════
# 7B · 概率电子云（3D 视觉高潮）
# ════════════════════════════════════════════════════════════════════
class Orbitals3D(ThreeDScene):
    """真实氢原子 |ψ_nlm|² 蒙特卡洛拒绝采样点云：1s 球对称 → 2p_z 双瓣 → 3d_z² 环腰哑铃。"""

    def _clamp_projected(
        self,
        pts,
        half_y: float = 2.30,
        half_x: float = 5.40,
        target: tuple = (0.0, -0.05),
        rounds: int = 3,
    ):
        """把投影越出舞台安全区的点沿质心径向拉回（防止长尾离群点压到底部公式或左上标牌）。"""
        pts = np.array(pts, dtype=float)
        center = pts.mean(axis=0)
        for _ in range(rounds):
            proj = project_xy(self, pts)
            dx = proj[:, 0] - target[0]
            dy = proj[:, 1] - target[1]
            ratio = np.ones(len(pts))
            over_y = np.abs(dy) > half_y
            over_x = np.abs(dx) > half_x
            ratio[over_y] = np.minimum(ratio[over_y], half_y / np.abs(dy[over_y]))
            ratio[over_x] = np.minimum(ratio[over_x], half_x / np.abs(dx[over_x]))
            if np.all(ratio >= 1.0):
                break
            pts = center + (pts - center) * ratio[:, None]
        return pts

    def _build_cloud(self, n: int, l: int, m: int, count: int, palette: dict):
        """采样 → 缩放裁剪 → 投影拟合 → 按方位角排序（让形态跃迁的对应点方向相近）。

        返回 (cloud, pts, colors, brightness)。
        """
        xyz, psi, _ = physics.sample_orbital(n, l, m, int(count * 1.2), seed=42)
        pts, psi_fit = fit_cloud(xyz, radius=2.2, percentile=99.0, n_keep=count, extras=(psi,))
        pts, psi_fit = fit_cloud_to_frame(
            self,
            pts,
            half_y=2.05,
            half_x=5.20,
            percentile=98.5,
            target=(0.0, -0.05),
            n_keep=count,
            extras=(psi_fit,),
        )
        pts = self._clamp_projected(pts, half_y=2.30, half_x=5.40)
        order = np.lexsort((np.linalg.norm(pts, axis=1), np.arctan2(pts[:, 1], pts[:, 0])))
        pts, psi_fit = pts[order], psi_fit[order]
        density = psi_fit**2
        brightness = np.clip((density / density.max()) ** 0.30, 0.32, 1.0)
        colors = [
            palette["accent"] if value >= 0 else palette["aux"][0] for value in psi_fit
        ]
        cloud = make_glow_cloud(
            pts,
            colors=colors,
            brightness=brightness,
            core_px=3.0,
            halo_px=8.0,
            halo_strength=0.26,
            bg=palette["bg"],
        )
        return cloud, pts, colors, brightness

    def construct(self) -> None:
        apply_era(self, "III")
        palette = ERA_PALETTES["III"]
        self.set_camera_orientation(phi=68 * DEGREES, theta=-45 * DEGREES)

        plaque, bar = build_hud(ACT_INDEX, ZH_TITLE, EN_SUBTITLE, "III")
        stardust = make_stardust(n=q(90, 200), bg=palette["bg"])

        count = q(1000, 2400)
        cloud_1s, pts_1s, colors_1s, bright_1s = self._build_cloud(1, 0, 0, count, palette)
        cloud_2p, _, _, _ = self._build_cloud(2, 1, 0, count, palette)
        cloud_3d, _, _, _ = self._build_cloud(3, 2, 0, count, palette)
        cloud_1s_backup = cloud_1s.copy()
        centroid = pts_1s.mean(axis=0)
        cloud_diffuse = make_glow_cloud(
            self._clamp_projected(
                centroid + (pts_1s - centroid) * 1.35, half_y=2.50, half_x=5.60
            ),
            colors=colors_1s,
            brightness=bright_1s * 0.55,
            core_px=3.0,
            halo_px=8.0,
            halo_strength=0.26,
            bg=palette["bg"],
        )

        labels = [
            inscription(r"\left|\psi_{1s}\right|^2"),
            inscription(r"\left|\psi_{2p_z}\right|^2"),
            inscription(r"\left|\psi_{3d_{z^2}}\right|^2"),
        ]

        legend_dot_pos = make_glow_dot(radius=0.045, color=palette["accent"])
        legend_dot_neg = make_glow_dot(radius=0.045, color=palette["aux"][0])
        legend_text_pos = en_text("phase +", font_size=15, color=TEXT_SUB)
        legend_text_neg = en_text("phase −", font_size=15, color=TEXT_SUB)
        legend = VGroup(
            VGroup(legend_dot_pos, legend_text_pos).arrange(RIGHT, buff=0.16),
            VGroup(legend_dot_neg, legend_text_neg).arrange(RIGHT, buff=0.16),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        legend.move_to(np.array([-5.70, -2.25, 0.0]))
        legend.set_z_index(10)

        lock_hud(self, plaque, bar, stardust, legend)
        lock_only(self, *labels)

        # ── 1. 1s 球对称概率云凝聚成形 ─────────────────────────────────────
        open_from_black(
            self,
            FadeIn(plaque),
            FadeIn(bar),
            FadeIn(stardust),
            FadeIn(cloud_diffuse),
            FadeIn(legend),
            run_time=1.2,
        )
        self.play(
            Transform(cloud_diffuse, cloud_1s),
            FadeIn(labels[0]),
            run_time=2.8,
            rate_func=EASE,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(3.0)

        # ── 2. 1s → 2p_z 正负相位双瓣哑铃 ──────────────────────────────────
        self.play(
            Transform(cloud_diffuse, cloud_2p),
            FadeOut(labels[0]),
            FadeIn(labels[1]),
            run_time=3.8,
            rate_func=EASE,
        )
        self.wait(3.0)

        # ── 3. 2p_z → 3d_z² 环腰哑铃 ───────────────────────────────────────
        self.play(
            Transform(cloud_diffuse, cloud_3d),
            FadeOut(labels[1]),
            FadeIn(labels[2]),
            run_time=3.8,
            rate_func=EASE,
        )
        self.wait(3.2)

        # ── 4. 回环：3d_z² → 1s（同一个 Ĥψ = Eψ 的不同解，为 Act 8 的 1s 云做衔接）──
        self.play(
            Transform(cloud_diffuse, cloud_1s_backup),
            FadeOut(labels[2]),
            FadeIn(labels[0]),
            run_time=3.4,
            rate_func=EASE,
        )
        self.wait(2.6)

        self.stop_ambient_camera_rotation()
        close_to_black(
            self,
            FadeOut(cloud_diffuse),
            FadeOut(labels[0]),
            FadeOut(legend),
            FadeOut(plaque),
            FadeOut(bar),
            FadeOut(stardust),
            run_time=0.9,
        )
