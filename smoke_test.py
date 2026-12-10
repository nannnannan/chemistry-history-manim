"""Environment smoke test for the Chemistry History Manim project.

Verifies:
1. Bilingual academic typography via Noto Serif SC / Noto Sans SC (Text, never LaTeX).
2. Publication-grade MathTex formulas via local LaTeX + dvisvgm.
3. Real NumPy/SciPy physical curve computation.
4. 3D camera scene (ThreeDScene) with fixed-in-frame bilingual HUD.
"""

from __future__ import annotations

import numpy as np
from manim import (
    BLUE_C,
    DOWN,
    DR,
    GRAY_B,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    UL,
    UP,
    Axes,
    Dot3D,
    FadeIn,
    FadeOut,
    MathTex,
    Scene,
    Text,
    ThreeDScene,
    VGroup,
    Write,
    Create,
)


def make_bilingual_plaque(zh_title: str, en_subtitle: str, accent: str = "#38E8FF") -> VGroup:
    title = Text(zh_title, font="Noto Serif SC", font_size=30, color="#F2F6FC")
    subtitle = Text(en_subtitle, font="Noto Sans SC", font_size=16, color="#9AA7B8")
    bar = Text("—", font="Noto Sans SC", font_size=22, color=accent)
    header = VGroup(bar, title).arrange(RIGHT, buff=0.18)
    plaque = VGroup(header, subtitle).arrange(DOWN, aligned_edge=LEFT, buff=0.10)
    plaque.to_corner(UL, buff=0.45)
    return plaque


class Smoke2D(Scene):
    """2D test: bilingual plaque + real Hydrogen 2s radial probability + MathTex."""

    def construct(self) -> None:
        self.camera.background_color = "#04060D"

        plaque = make_bilingual_plaque(
            "1926 · 波函数与径向概率",
            "Schrödinger Wavefunction · Smoke Test",
            accent="#38E8FF",
        )
        axes = Axes(
            x_range=[0, 14, 2],
            y_range=[0, 0.25, 0.05],
            x_length=8.2,
            y_length=3.6,
            axis_config={"color": "#4E627A", "include_tip": False},
        ).shift(DOWN * 0.15)

        # Exact Hydrogen 2s radial probability density: P_2s(r) = 4*pi*r^2*|psi_2s(r)|^2 = r^2*|R_20(r)|^2 (a0 = 1)
        curve = axes.plot(
            lambda r: 0.5 * (r**2) * ((1.0 - 0.5 * r) ** 2) * np.exp(-r),
            x_range=[0.0, 14.0],
            color="#38E8FF",
            stroke_width=3.5,
        )
        formula = MathTex(
            r"\hat{H}\psi = E\psi \quad,\quad P_{2s}(r) = r^2 |R_{20}(r)|^2",
            font_size=32,
            color="#E8F1FF",
        ).to_edge(DOWN, buff=0.45)

        self.play(FadeIn(plaque, shift=DOWN * 0.15), run_time=0.6)
        self.play(Create(axes), run_time=0.5)
        self.play(Create(curve), Write(formula), run_time=1.0)
        self.wait(0.6)
        self.play(FadeOut(VGroup(plaque, axes, curve, formula)), run_time=0.4)


class Smoke3D(ThreeDScene):
    """3D test: fixed bilingual plaque + sampled 2p_z probability cloud."""

    def construct(self) -> None:
        self.camera.background_color = "#04060D"
        self.set_camera_orientation(phi=70 * PI / 180, theta=-45 * PI / 180)

        plaque = make_bilingual_plaque(
            "1926 · 3D 量子电子云",
            "Hydrogen 2p_z Orbital · 3D Verification",
            accent="#FF4D8D",
        )
        formula = MathTex(
            r"|\psi_{2p_z}(r,\theta)|^2 \propto r^2 e^{-r}\cos^2\theta",
            font_size=30,
            color="#E8F1FF",
        ).to_edge(DOWN, buff=0.4)
        self.add_fixed_in_frame_mobjects(plaque, formula)

        rng = np.random.default_rng(42)
        pts = []
        colors = []
        while len(pts) < 220:
            xyz = rng.uniform(-7.0, 7.0, size=3)
            r = float(np.linalg.norm(xyz))
            if r < 1e-6:
                continue
            cos_t = xyz[2] / r
            prob = (r**2) * np.exp(-r) * (cos_t**2)
            # Max of r^2*exp(-r) is 4*exp(-2) ~= 0.5413
            if rng.uniform(0.0, 0.55) < prob:
                pts.append(xyz * 0.42)
                colors.append("#38E8FF" if xyz[2] >= 0 else "#FF4D8D")

        cloud = VGroup(
            *[
                Dot3D(point=p, radius=0.045, color=c, resolution=(4, 4))
                for p, c in zip(pts, colors)
            ]
        )

        self.play(FadeIn(plaque), Write(formula), FadeIn(cloud), run_time=0.9)
        self.begin_ambient_camera_rotation(rate=0.45)
        self.wait(1.2)
        self.stop_ambient_camera_rotation()
        self.play(FadeOut(cloud), FadeOut(plaque), FadeOut(formula), run_time=0.4)
