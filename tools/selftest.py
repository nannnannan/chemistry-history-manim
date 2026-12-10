# -*- coding: utf-8 -*-
"""selftest.py — common.py / physics.py 自检场景（开发期用，不属于正片）。

    .\\render.ps1 -File tools\\selftest.py -Scene SelfTest2D -Quality preview
    .\\render.ps1 -File tools\\selftest.py -Scene SelfTest3D -Quality preview
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    UP,
    Axes,
    Create,
    FadeIn,
    FadeOut,
    Group,
    Scene,
    ThreeDScene,
    VGroup,
)

import physics
from common import (
    DensityField,
    apply_era,
    build_hud,
    en_text,
    fit_cloud,
    inscription,
    lock_hud,
    make_glow_cloud,
    make_glow_dot,
    make_platonic,
    make_soft_blob,
    make_stardust,
    q,
    safe_report,
    zh_text,
)


class SelfTest2D(Scene):
    """2D：HUD + 发光粒子 + 密度场 + 径向概率曲线 + 铭文 + 希腊字形检查。"""

    def construct(self) -> None:
        apply_era(self, "III")
        plaque, bar = build_hud(6, "1913 · 量子跃迁与氢光谱", "Bohr Orbits & Balmer Spectrum", "III")

        stardust = make_stardust(n=q(90, 200), bg="#04060D")
        glow = make_glow_dot(ORIGIN, radius=0.07, color="#38E8FF")
        blob = make_soft_blob(
            center=LEFT * 4.6 + DOWN * 0.6, radius=1.1, color="#7C6CFF", peak_opacity=0.45
        )

        field = DensityField(
            lambda X, Y: physics.h2_density(X, Y, 0.74, sign=1),
            x_range=(1.6, 5.6),
            y_range=(-2.1, 0.9),
            grid_w=q(160, 320),
            grid_h=q(150, 300),
            color="#38E8FF",
            gamma=0.5,
        )

        axes = Axes(
            x_range=[0, 14, 2],
            y_range=[0, 0.25, 0.05],
            x_length=4.6,
            y_length=2.6,
            axis_config={"color": "#4E627A", "include_tip": False},
        ).move_to(LEFT * 2.6 + DOWN * 0.5)
        curves = VGroup(
            *[
                axes.plot(
                    lambda r, n=n, l=l: physics.radial_probability(n, l, r),
                    x_range=[0.0, 14.0],
                    color=c,
                    stroke_width=2.6,
                )
                for (n, l, c) in ((1, 0, "#38E8FF"), (2, 0, "#FFD166"), (2, 1, "#FF4D8D"))
            ]
        )

        greek = VGroup(
            en_text("ἄτομος", font_size=22, color="#E8DFC8"),
            en_text("ατομος", font_size=22, color="#E8DFC8"),
            zh_text("原子 · 不可分", font_size=22),
        ).arrange(RIGHT, buff=0.5).move_to(RIGHT * 3.6 + UP * 1.9)

        ins = inscription(r"E_n = -\frac{13.6\,\mathrm{eV}}{n^2}\quad,\quad \Delta E = h\nu = \frac{hc}{\lambda}")

        self.add(stardust)
        self.play(FadeIn(plaque, shift=DOWN * 0.12), FadeIn(bar), run_time=0.8)
        self.play(FadeIn(glow), FadeIn(blob), FadeIn(field), FadeIn(greek), run_time=0.8)
        self.play(Create(axes), Create(curves), FadeIn(ins), run_time=1.2)
        self.wait(1.0)
        print("SAFE:", safe_report(plaque, bar, ins, axes, field, greek))
        # 注意：ImageMobject / PMobject 不是 VMobject，混合分组必须用 Group 而非 VGroup
        self.play(
            FadeOut(Group(plaque, bar, glow, blob, field, axes, curves, greek, ins)), run_time=0.6
        )


class SelfTest3D(ThreeDScene):
    """3D：锁定 HUD + 正四面体 + 真实 2p_z 概率点云（PMobject）+ 环绕镜头。"""

    def construct(self) -> None:
        apply_era(self, "I")
        self.set_camera_orientation(phi=68 * PI / 180, theta=-40 * PI / 180)
        plaque, bar = build_hud(1, "c. 400 BCE · 四元素与微粒", "Classical Elements & Atomos", "I")
        ins = inscription(r"\theta = 2\arctan\!\left(\frac{k}{b}\right)")
        lock_hud(self, plaque, bar, ins)

        tetra = make_platonic("tetrahedron", edge_length=1.9, color="#D4AF37")

        xyz, psi, dens = physics.sample_orbital(2, 1, 0, q(700, 1800), seed=42)
        pts, psi_fit = fit_cloud(
            xyz, radius=2.2, percentile=99.0, n_keep=q(700, 1800), extras=(psi,)
        )
        colors = ["#D4AF37" if v >= 0 else "#C85A32" for v in psi_fit]
        cloud = make_glow_cloud(pts, colors=colors, core_px=3.0, halo_px=8.0, bg="#0E0C0A")
        cloud.shift(RIGHT * 3.2)

        self.play(FadeIn(plaque), FadeIn(bar), FadeIn(ins), run_time=0.7)
        self.play(FadeIn(tetra), FadeIn(cloud), run_time=1.0)
        self.begin_ambient_camera_rotation(rate=0.5)
        self.wait(1.6)
        self.stop_ambient_camera_rotation()
        self.play(
            FadeOut(tetra), FadeOut(cloud), FadeOut(plaque), FadeOut(bar), FadeOut(ins), run_time=0.5
        )
