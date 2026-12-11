# -*- coding: utf-8 -*-
"""
act7_schrodinger.py — Act 7 · 波函数与概率电子云
（1926 · Standing Waves & Schrödinger Orbitals）

两个独立场景类（2D / 3D 严格分离）：
  - DeBroglieRadial  [2D Scene]        玻尔圆轨 → 德布罗意驻波圆环 → Ĥψ = Eψ → 真实径向概率密度
  - Orbitals3D       [3D ThreeDScene]  蒙特卡洛拒绝采样的真实氢原子概率点云：1s → 2p_z → 3d_z²

V3 改动摘要（2026-12-10）：
  · HUD：ACT_INDEX 拆成 ACT_INDEX_RADIAL(7) / ACT_INDEX_ORBITALS(8)，底栏读数各归其位。
  · 铭文：font_size 下调，保证高度 ≤ 0.36（底栏带 y ∈ [-3.13, -2.77]）。
  · 特效：历史锚点卡（history_card）、冲突印章（make_stamp / stamp_slam）、
          局部放大镜（make_lens）、金句定格（quote_card）、尺度穿刺（zoom_through）。
  · 版面：7B 图例上移、点云按整段环境旋转的最坏投影收紧（下缘 ≥ -2.60）。

────────────────────────────────────────────────────────────────────────
Soundtrack Cue（配乐情绪与节拍建议 · 已按 V3 时间轴校准）
────────────────────────────────────────────────────────────────────────
器乐音色：
  · 底色：低音弦乐（cello / contrabass）长持续音 + 玻璃质感合成器 pad（低通、慢起音）
  · 点状音型：竖琴与钢片琴（celesta）做“量子化”的离散音高，呼应分立能级与驻波整数条件
  · 7B 进入后：加入温暖的弦乐群（viola / violin 分部）与极轻的低频脉冲，支撑 3D 环绕的悬浮感
情绪弧线：
  · 7A 0–3s：1926 薛定谔历史锚点落定（克制、略带挽歌感）
  · 7A 7–9s：非整数驻波（n = 2.5）首尾错开 —— 轻微不安、悬置（朱红印章）
  · 7A 10–22s：整数驻波共振（n = 3 / 4 / 5，每次闭合都是一个干净的“解决”音）
  · 7A 23–27s：经典轨迹消融为 Ĥψ = Eψ —— 静场、换根音
  · 7A 28–37s：1s / 2s / 2p 三条径向概率密度曲线依次浮现 —— 庄重、学术感
  · 7B 0–6s：弥散点云凝聚为 1s 球对称云 —— 安宁、悬浮（琥珀印章「经典轨道」退场）
  · 7B 9–19s：1s → 2p_z 双瓣 → 3d_z² 环腰哑铃（丰盈展开，7B 顶点）
  · 7B 22–27s：回环到 1s —— 释然，为 Act 8 的两个 1s 电子云做铺垫
高潮卡点（V3 实际时间轴，秒；预览成片 7A = 40.7 s / 7B = 29.3 s）：
  · 7A ≈  0.80s  薛定谔历史锚点卡落定（幕间光爆收束之后）
  · 7A ≈  8.55s  n = 2.5 驻波成形、首尾错开 —— 朱红印章 + 悬置和弦
  · 7A ≈ 12.20s  n = 3 驻波闭合 —— 竖琴琶音
  · 7A ≈ 13.20s  接缝局部放大镜 —— 波形首尾严丝合缝
  · 7A ≈ 16.45s  n = 4 闭合 —— 第二个解决音
  · 7A ≈ 20.70s  n = 5 闭合 —— 第三个解决音，随后全乐队收束
  · 7A ≈ 25.85s  Ĥψ = Eψ 浮现 —— 低音弦乐换根音
  · 7A ≈ 28.05s  尺度穿刺：旧的 Ĥψ 铭文与光晕冲出画面
  · 7A ≈ 30.65s  1s 径向概率曲线完成 —— 钢片琴单音
  · 7A ≈ 36.25s  1s / 2s / 2p 三条曲线同框 —— 7A 情绪顶点
  · 7A ≈ 37.65s  金句定格
  · 7A ≈ 40.15s  收尾（尺度穿刺 + 光爆）
  · 7B ≈  1.20s  玻恩历史锚点卡落定
  · 7B ≈  3.20s  弥散概率云开始凝聚 —— 弦乐群进入
  · 7B ≈  6.00s  1s 球对称云成形 —— 第一个稳定和弦 + 琥珀印章
  · 7B ≈ 12.95s  2p_z 双瓣成形 —— 张力上升（正负相位对峙）
  · 7B ≈ 19.35s  3d_z² 环腰哑铃成形 —— 7B 情绪顶点
  · 7B ≈ 19.95s  赤道环局部放大镜
  · 7B ≈ 25.55s  回环到 1s —— 释然
  · 7B ≈ 28.35s  尺度穿刺交棒
  · 7B ≈ 29.25s  收尾（光爆）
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
import vfx
from common import (
    EASE,
    ERA_PALETTES,
    TEXT_SUB,
    apply_era,
    build_hud,
    camera_axes,
    clear_updaters_recursive,
    close_to_black,
    cue,
    en_text,
    fade_to_invisible,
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
from vfx import (
    STAMP_AMBER,
    STAMP_RED,
    card_in,
    history_card,
    make_counter,
    make_lens,
    make_stamp,
    pulse_rings,
    quote_card,
    roll_counter,
    stamp_slam,
    zoom_through,
)

ACT_INDEX_RADIAL = 7      # 1926 · 苏黎世 · SCHRÖDINGER
ACT_INDEX_ORBITALS = 8    # 1926 · 哥廷根 · BORN · ORBITALS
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
        plaque, bar = build_hud(ACT_INDEX_RADIAL, ZH_TITLE, EN_SUBTITLE, "III")
        stardust = make_stardust(n=q(80, 180), bg=palette["bg"])
        self.add(stardust)

        # 幕间光爆收束后再落历史锚点：卡片不能压在上一幕的光爆上
        open_from_black(self, FadeIn(plaque), FadeIn(bar), run_time=0.8)

        # ── 0. 历史锚点：1926 · 苏黎世 · 薛定谔 ────────────────────────
        card = history_card(
            "1926", "薛定谔", "Erwin Schrödinger", "1887 – 1961", "苏黎世", era="III"
        )
        card.move_to([-4.05, 0.55, 0.0])
        self.play(card_in(card), run_time=0.5)
        self.wait(1.3)
        self.play(*fade_to_invisible(card), run_time=0.45)
        self.remove(*card.get_family())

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

        # 冲突印章：非整数驻波无法闭合
        stamp = make_stamp(
            "整数个波长才闭合", "ONLY INTEGER WAVELENGTHS CLOSE", color=STAMP_RED, font_size=28
        )
        stamp.move_to([-4.40, 1.55, 0.0])

        self.play(
            FadeOut(orbit), FadeOut(electron), waves.animate.set_value(2.5), run_time=1.5
        )
        self.add(ring)
        self.add(stamp)
        self.play(stamp_slam(self, stamp, run_time=0.55, shake=0.05), run_time=0.55)
        self.play(FadeIn(readout), FadeIn(ins_wave), run_time=0.9)
        self.wait(0.7)

        # n = 3 闭合：放大镜聚焦接缝
        seam = VMobject(color=accent, stroke_width=3.0)
        th = np.linspace(-0.42, 0.42, 72)
        rr = radius + 0.20 * np.sin(3.0 * th)
        seam.set_points_smoothly(
            np.column_stack(
                [rr * np.cos(th), rr * np.sin(th), np.zeros_like(th)]
            )
            + np.array([center[0] + radius, center[1], 0.0])
        )
        seam_small = seam.copy().scale(0.30)
        lens = make_lens(seam_small, center=[-4.30, -1.35, 0.0], radius=0.88, scale=3.2)

        for target in (3.0, 4.0, 5.0):
            self.play(waves.animate.set_value(target), run_time=1.5)
            if target == 3.0:
                cue(self, "shimmer", dt=0.0)   # n = 3 首次闭合：解法时刻
            self.play(pulse.animate.set_value(1.0), run_time=0.45, rate_func=EASE)
            self.play(pulse.animate.set_value(0.0), run_time=0.55, rate_func=EASE)
            if target == 3.0:
                self.play(FadeIn(lens), run_time=0.5)
                self.play(*fade_to_invisible(stamp), run_time=0.45)
                self.remove(stamp)
                self.wait(0.8)
            else:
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
            *fade_to_invisible(lens, seam_small),
            run_time=1.0,
        )
        self.remove(ring, readout, nucleus, ins_wave, lens, seam_small)
        self.play(
            FadeIn(ins_schrodinger, shift=UP * 0.12),
            FadeIn(psi_glow),
            run_time=1.4,
        )
        cue(self, "sub", dt=0.0)   # 范式反转：轨道 -> 波函数
        self.wait(1.4)

        # ── 4. 尺度穿刺：旧的 Ĥψ=Eψ 铭文与光晕被放大冲出画面 ──────────────
        self.play(
            *zoom_through(
                self,
                center=center,
                factor=6.0,
                run_time=0.8,
                exclude=(plaque, bar, stardust),
            ),
            run_time=0.8,
        )
        self.remove(ins_schrodinger, psi_glow)

        # ── 5. 氢原子真实径向概率密度 P_nl(r) = r²|R_nl(r)|² ────────────────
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

        ins_radial = inscription(r"P_{nl}(r) = r^2\left|R_{nl}(r)\right|^2", font_size=28)

        self.play(
            Create(axes),
            FadeIn(x_label),
            FadeIn(y_label),
            run_time=1.2,
        )
        self.play(Create(curves[0]), FadeIn(curve_labels[0]), FadeIn(ins_radial), run_time=1.4)
        self.wait(0.8)
        self.play(Create(curves[1]), FadeIn(curve_labels[1]), run_time=1.4)
        self.play(Create(node_line), FadeIn(node_label), run_time=0.8)
        self.wait(1.2)
        self.play(Create(curves[2]), FadeIn(curve_labels[2]), run_time=1.4)
        self.wait(0.8)

        # ── 6. 金句定格 ────────────────────────────────────────────────
        quote = quote_card(
            "轨道只是我们画给看不见的电子的地图",
            "the orbit is only a map we draw",
            size=28,
        )
        quote.move_to([0.0, 2.26, 0.0])
        self.play(FadeIn(quote, shift=UP * 0.12), run_time=0.6)
        self.wait(1.0)
        self.play(FadeOut(quote), run_time=0.6)
        self.remove(quote)

        problems = safe_report(
            plaque, bar, ins_radial, axes, x_label, y_label, curve_labels, node_label
        )
        print("SAFE 7A:", problems)

        clear_updaters_recursive(VGroup(curves, axes, curve_labels))
        live = [
            plaque,
            bar,
            axes,
            x_label,
            y_label,
            curves,
            curve_labels,
            node_line,
            node_label,
            ins_radial,
        ]
        close_to_black(self, *fade_to_invisible(*live), run_time=0.9)
        self.remove(*live)


# ════════════════════════════════════════════════════════════════════
# 7B · 概率电子云（3D 视觉高潮）
# ════════════════════════════════════════════════════════════════════
class Orbitals3D(ThreeDScene):
    """真实氢原子 |ψ_nlm|² 蒙特卡洛拒绝采样点云：1s 球对称 → 2p_z 双瓣 → 3d_z² 环腰哑铃。"""

    def _clamp_projected(
        self,
        pts,
        half_y: float = 1.95,
        half_x: float = 5.20,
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

    def _fit_over_rotation(self, pts, half_y: float = 2.50, half_x: float = 5.35):
        """按整段环境旋转（θ 从 -45° 到 +138°）的最坏投影收紧点云。

        环境旋转期间点云的屏幕高度会漂移（近端透视放大 + 长尾离群点），
        只在初始朝向钳制是不够的 —— 这里直接扫描全旋转区间，
        保证任意时刻点云下缘都 ≥ -2.60，不压到底部铭文带与字幕带。
        """
        pts = np.array(pts, dtype=float)
        cam = self.camera
        phi0, theta0, zoom0 = cam.get_phi(), cam.get_theta(), cam.get_zoom()
        centroid = pts.mean(axis=0)
        worst_y = 1e-6
        worst_x = 1e-6
        try:
            for deg in np.arange(-45.0, 141.0, 10.0):
                cam.set_phi(phi0)
                cam.set_theta(float(deg) * DEGREES)
                proj = project_xy(self, pts)
                worst_y = max(worst_y, float(np.abs(proj[:, 1] + 0.05).max()))
                worst_x = max(worst_x, float(np.abs(proj[:, 0]).max()))
        finally:
            cam.set_phi(phi0)
            cam.set_theta(theta0)
            cam.set_zoom(zoom0)
        s = min(1.0, half_y / worst_y, half_x / worst_x)
        if s < 1.0:
            pts = centroid + (pts - centroid) * s
        # 缩放后重新把投影中心对回画面目标点
        proj = project_xy(self, pts)
        dx = 0.0 - float(proj[:, 0].mean())
        dy = -0.05 - float(proj[:, 1].mean())
        right, up = camera_axes(self)
        pts = pts + dx * right + dy * up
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
            half_y=1.75,
            half_x=4.90,
            percentile=98.5,
            target=(0.0, -0.05),
            n_keep=count,
            extras=(psi_fit,),
        )
        pts = self._clamp_projected(pts, half_y=1.95, half_x=5.20)
        pts = self._fit_over_rotation(pts, half_y=2.48, half_x=5.30)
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

        plaque, bar = build_hud(ACT_INDEX_ORBITALS, ZH_TITLE, EN_SUBTITLE, "III")
        stardust = make_stardust(n=q(90, 200), bg=palette["bg"])

        count = q(1000, 2400)
        cloud_1s, pts_1s, colors_1s, bright_1s = self._build_cloud(1, 0, 0, count, palette)
        cloud_2p, _, _, _ = self._build_cloud(2, 1, 0, count, palette)
        cloud_3d, _, _, _ = self._build_cloud(3, 2, 0, count, palette)
        cloud_1s_backup = cloud_1s.copy()
        centroid = pts_1s.mean(axis=0)
        cloud_diffuse = make_glow_cloud(
            self._clamp_projected(
                centroid + (pts_1s - centroid) * 1.35, half_y=2.10, half_x=5.45
            ),
            colors=colors_1s,
            brightness=bright_1s * 0.55,
            core_px=3.0,
            halo_px=8.0,
            halo_strength=0.26,
            bg=palette["bg"],
        )

        labels = [
            inscription(r"\left|\psi_{1s}\right|^2", font_size=23),
            inscription(r"\left|\psi_{2p_z}\right|^2", font_size=23),
            inscription(r"\left|\psi_{3d_{z^2}}\right|^2", font_size=23),
        ]

        legend_dot_pos = make_glow_dot(radius=0.045, color=palette["accent"])
        legend_dot_neg = make_glow_dot(radius=0.045, color=palette["aux"][0])
        legend_text_pos = en_text("phase +", font_size=15, color=TEXT_SUB)
        legend_text_neg = en_text("phase −", font_size=15, color=TEXT_SUB)
        legend = VGroup(
            VGroup(legend_dot_pos, legend_text_pos).arrange(RIGHT, buff=0.16),
            VGroup(legend_dot_neg, legend_text_neg).arrange(RIGHT, buff=0.16),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        legend.move_to(np.array([-5.70, -2.00, 0.0]))
        legend.set_z_index(10)

        lock_hud(self, plaque, bar, stardust, legend)
        lock_only(self, *labels)

        # ── 历史锚点：1926 · 哥廷根 · 玻恩 ──────────────────────────────
        card = history_card(
            "1926", "玻恩", "Max Born", "1882 – 1970", "哥廷根", era="III"
        )
        card.move_to([-4.15, 1.70, 0.0])
        lock_only(self, card)

        # ── 冲突印章（琥珀）：经典轨道语言退场 ─────────────────────────────
        stamp = make_stamp(
            "经典轨道", "THE BOHR ORBIT", color=STAMP_AMBER, font_size=26
        )
        stamp.move_to([-3.95, -1.15, 0.0])
        lock_only(self, stamp)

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
        self.play(card_in(card), run_time=0.5)
        self.wait(1.1)
        self.play(*fade_to_invisible(card), run_time=0.4)
        self.remove(*card.get_family())
        self.remove_fixed_in_frame_mobjects(card)
        self.play(
            Transform(cloud_diffuse, cloud_1s),
            FadeIn(labels[0]),
            run_time=2.8,
            rate_func=EASE,
        )
        self.add(stamp)
        self.play(stamp_slam(self, stamp, run_time=0.55, shake=0.0, rings=False), run_time=0.55)
        self.begin_ambient_camera_rotation(rate=0.11)
        self.wait(2.6)

        # ── 2. 1s → 2p_z 正负相位双瓣哑铃 ──────────────────────────────────
        self.play(
            Transform(cloud_diffuse, cloud_2p),
            FadeOut(labels[0]),
            FadeIn(labels[1]),
            run_time=3.8,
            rate_func=EASE,
        )
        self.remove(labels[0])
        self.wait(2.6)

        # ── 3. 2p_z → 3d_z² 环腰哑铃 ───────────────────────────────────────
        # 局部放大镜：赤道负相位环（2D 示意，锁定在镜头平面）
        equator = VGroup(
            Circle(radius=0.42, color=palette["aux"][0], stroke_width=2.4),
            Circle(radius=0.16, color=palette["accent"], stroke_width=1.8),
        ).move_to([0.0, -0.05, 0.0])
        lock_only(self, equator)
        lens = make_lens(
            equator, center=[-4.35, 1.05, 0.0], radius=0.85, scale=2.4, connect=False
        )
        lock_only(self, lens)

        self.play(
            Transform(cloud_diffuse, cloud_3d),
            FadeOut(labels[1]),
            FadeIn(labels[2]),
            FadeIn(equator),
            run_time=3.8,
            rate_func=EASE,
        )
        cue(self, "shimmer", dt=0.0)   # 3d_z2 环腰哑铃成形：7B 顶点
        self.remove(labels[1])
        self.play(FadeIn(lens), run_time=0.6)
        self.wait(2.2)

        # ── 4. 回环：3d_z² → 1s（同一个 Ĥψ = Eψ 的不同解，为 Act 8 的 1s 云做衔接）──
        self.play(
            Transform(cloud_diffuse, cloud_1s_backup),
            FadeOut(labels[2]),
            FadeIn(labels[0]),
            run_time=3.4,
            rate_func=EASE,
        )
        self.remove(labels[2])
        self.wait(2.0)

        # ── 5. 尺度穿刺交棒：电子云 → 分子尺度 ────────────────────────────
        self.play(
            *zoom_through(
                self,
                center=ORIGIN,
                factor=3.2,
                run_time=0.8,
                exclude=(plaque, bar, stardust, legend, labels[0], lens, equator),
            ),
            run_time=0.8,
        )

        self.stop_ambient_camera_rotation()
        live = [plaque, bar, legend, cloud_diffuse, labels[0]]
        close_to_black(self, *fade_to_invisible(*live), run_time=0.9)
        self.remove(*live)
