# -*- coding: utf-8 -*-
"""
act6_bohr.py — Act 6 · 量子跃迁与氢原子光谱（1913）
              Bohr Quantized Orbits & Balmer Spectrum  [2D · Era III]

内容：
  * n = 1…6 分立量子态的同心圆轨道（半径 r_n = n² a₀，数值取自 physics.bohr_radius）
  * 右侧能级阶梯（高度由 physics.bohr_energy(n) = −13.6 eV/n² 真实映射，
    为保证 n=4,5,6 三个邻近能级可读，纵向采用 log(−E) 压缩并在右侧直接标注真实 eV 数值）
  * 电子由 n = 3,4,5,6 → 2 跃迁时释放波包光子，颜色严格取自 physics.balmer_lines()
    （Hα #FF2A2A / Hβ #00E5FF / Hγ #3B4BFF / Hδ #7A28FF）
  * 底部光谱仪：暗色光谱带 + 真实波长刻度，四条锐利发射谱线按 656.28 / 486.14 /
    434.05 / 410.18 nm 线性映射落在谱带上

Soundtrack Cue（配乐情绪与节拍建议）
  器乐   ：稀疏钢琴单音 + 低频持续 pad + 极轻金属泛音铃（bell），纯器乐、无人声、无解说。
  情绪弧线：①「悬问」单音悬停（4/4，72 BPM）→ ②「秩序」轨道层层铺开 → ③「认知」能级阶梯浮现
            → ④「绽放」四次量子跃迁，每次一枚清脆高音泛音 → ⑤「余韵」四线同亮后的长静默凝视。
  节拍建议：每次光子的 bell 泛音精确落在“光子击中谱线、光谱线点亮”的那一帧；
            低频 pad 在 E_n = −13.6 eV/n² 铭文出现时进入，在 ΔE = hν = hc/λ 铭文处做一次半拍留白。
  卡点预估（按实测 56.9 s 时间轴）：第 1 次跃迁 Hα 击中 ≈ 00:23，Hβ ≈ 00:31，
            Hγ ≈ 00:39，Hδ ≈ 00:47；高潮（四线同亮 + ΔE 铭文）≈ 00:50；
            片尾静默凝视 00:51–00:56 后落黑。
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
    ORIGIN,
    RIGHT,
    Arrow,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    Rectangle,
    Scene,
    VGroup,
    ValueTracker,
    rate_functions,
)

import physics
from common import (
    EASE,
    apply_era,
    build_hud,
    close_to_black,
    inscription,
    make_glow_dot,
    open_from_black,
    safe_report,
)

# ─────────────────────────── 画面常量 ───────────────────────────
ERA = "III"
BG = "#04060D"
ACCENT = "#38E8FF"          # 量子电光青
STEEL = "#5A6E86"           # 轨道 / 静止能级
STEEL_LIT = "#9FB4CC"       # n=1, n=2 基态能级
GOLD = "#FFD166"            # 光子金（激发吸收）

# 轨道系统（左上）
ORBIT_CENTER = np.array([-3.30, 0.85, 0.0])
ORBIT_SCALE = 1.60 / 36.0   # 场景单位 / a₀²  →  n=6 轨道半径 = 1.60
N_LEVELS = 6

# 能级阶梯（右上）
LADDER_X0, LADDER_X1 = 2.15, 4.30
LADDER_LABEL_X = 4.70
LADDER_ENERGY_X = 6.48
LADDER_Y_TOP, LADDER_Y_BOT = 2.45, -2.45
LADDER_ARROW_X = 3.20

# 光谱带（下方）
BAND_X0, BAND_X1 = -6.20, 0.90
BAND_Y = -1.95
BAND_H = 0.46
AXIS_Y = -2.32
LAM_MIN, LAM_MAX = 400.0, 700.0


def orbit_radius(n: float) -> float:
    """玻尔轨道半径（场景单位）：r_n = n² a₀，取自 physics.bohr_radius。"""
    return ORBIT_SCALE * float(physics.bohr_radius(n))


def energy_to_y(energy_ev: float) -> float:
    """能级高度：真实能量 → 画面纵坐标。

    纵向采用 log(−E) 压缩（单调，源自真实 bohr_energy 数值），
    否则 n = 4,5,6 三个能级（−0.850 / −0.544 / −0.378 eV）在等能量轴上会挤成一条线，
    标注将互相重叠；压缩后在每条能级右侧直接给出真实 eV 数值。
    """
    lo = math.log(-float(physics.bohr_energy(N_LEVELS)))
    hi = math.log(-float(physics.bohr_energy(1)))
    t = (math.log(-float(energy_ev)) - lo) / (hi - lo)
    return LADDER_Y_TOP - t * (LADDER_Y_TOP - LADDER_Y_BOT)


def lam_to_x(lam_nm: float) -> float:
    """真实波长 → 光谱带横坐标（线性映射，400–700 nm）。"""
    return BAND_X0 + (lam_nm - LAM_MIN) / (LAM_MAX - LAM_MIN) * (BAND_X1 - BAND_X0)


def make_photon(color: str) -> VGroup:
    """波包光子：高亮核心 + 两圈向外扩散的波纹。"""
    core = make_glow_dot(ORIGIN, radius=0.055, color=color)
    rings = VGroup(
        *[
            Circle(radius=0.14, color=color, stroke_width=1.8, fill_opacity=0, stroke_opacity=0.8)
            for _ in range(2)
        ]
    )
    group = VGroup(rings, core)
    group.rings = rings
    group.core = core
    return group


def photon_updater(group: VGroup, start: np.ndarray, end: np.ndarray, color: str, tracker: ValueTracker):
    """让光子沿直线飞行，并在飞行途中持续发出扩散波纹。"""

    def upd(m, dt):
        t = float(np.clip(tracker.get_value(), 0.0, 1.0))
        pos = start + (end - start) * t
        m.move_to(pos)
        for i, ring in enumerate(m.rings):
            ph = (t * 2.4 + i * 0.5) % 1.0
            r = 0.11 + 0.26 * ph
            op = 0.85 * (1.0 - ph) ** 1.6
            ring.become(
                Circle(
                    radius=r, color=color, stroke_width=1.8, fill_opacity=0, stroke_opacity=op
                ).move_to(pos)
            )
            ring.set_fill(opacity=0)
            ring.set_stroke(opacity=op)

    return upd


class BohrSpectrum(Scene):
    """Act 6 · 量子跃迁与氢原子光谱（2D）。"""

    def construct(self) -> None:
        apply_era(self, ERA)
        plaque, bar = build_hud(
            6,
            "1913 · 量子跃迁与氢光谱",
            "Bohr Quantized Orbits & Balmer Spectrum",
            ERA,
        )
        open_from_black(self, FadeIn(plaque, shift=DOWN * 0.12), FadeIn(bar), run_time=0.8)

        lines = physics.balmer_lines()          # n=3,4,5,6 → 2，真实波长与 HEX 色值
        self._build_orbits()
        self._build_ladder()
        self._build_spectrometer(lines)
        self._run_transitions(lines)

        # ── 收尾铭文与凝视 ──
        self.inscription_delta = inscription(r"\Delta E = h\nu = \frac{hc}{\lambda}")
        self.play(FadeIn(self.inscription_delta), run_time=1.0)
        self.wait(3.0)
        self.wait(2.0)

        print("SAFE:", safe_report(plaque, bar, self.inscription_delta))
        close_to_black(
            self,
            FadeOut(
                VGroup(
                    plaque,
                    bar,
                    self.orbits,
                    self.nucleus,
                    self.electron,
                    self.ladder,
                    self.level_labels,
                    self.energy_labels,
                    self.arrows,
                    self.band,
                    self.band_axis,
                    self.band_ticks,
                    self.band_labels,
                    self.spectral_lines,
                    self.inscription_delta,
                )
            ),
            run_time=0.9,
        )

    # ─────────────────────── 子画面：轨道 ───────────────────────
    def _build_orbits(self) -> None:
        self.nucleus = make_glow_dot(ORBIT_CENTER, radius=0.075, color=GOLD)

        self.orbits = VGroup()
        for n in range(1, N_LEVELS + 1):
            r = orbit_radius(n)
            circle = Circle(
                radius=r,
                color=ACCENT if n == 2 else STEEL,
                stroke_width=1.5 if n == 2 else 1.1,
                stroke_opacity=0.85 if n == 2 else 0.5,
            ).move_to(ORBIT_CENTER)
            self.orbits.add(circle)

        self.theta = ValueTracker(math.radians(118))
        self.orbit_n = ValueTracker(3.0)

        self.electron = make_glow_dot(ORBIT_CENTER, radius=0.062, color=ACCENT)

        def electron_updater(m, dt):
            r = orbit_radius(self.orbit_n.get_value())
            th = self.theta.get_value()
            m.move_to(
                ORBIT_CENTER
                + r * np.array([math.cos(th), math.sin(th), 0.0])
            )

        self.electron.add_updater(electron_updater)

        # 轨道逐层铺开
        self.play(FadeIn(self.nucleus), run_time=0.8)
        for i, circle in enumerate(self.orbits):
            self.play(Create(circle), run_time=0.45)
        self.play(FadeIn(self.electron), run_time=0.6)
        self.wait(1.6)

        # 能级铭文
        self.inscription_energy = inscription(r"E_n = -\frac{13.6\,\mathrm{eV}}{n^2}")
        self.play(FadeIn(self.inscription_energy), run_time=1.0)
        self.wait(2.8)
        self.play(FadeOut(self.inscription_energy), run_time=0.8)

    # ─────────────────────── 子画面：能级阶梯 ───────────────────────
    def _build_ladder(self) -> None:
        self.level_lines = VGroup()
        self.level_labels = VGroup()
        self.energy_labels = VGroup()

        for n in range(1, N_LEVELS + 1):
            e = float(physics.bohr_energy(n))
            y = energy_to_y(e)
            lit = n <= 2
            line = Line(
                [LADDER_X0, y, 0.0],
                [LADDER_X1, y, 0.0],
                stroke_width=2.0 if lit else 1.2,
                color=STEEL_LIT if lit else STEEL,
                stroke_opacity=0.95 if lit else 0.55,
            )
            self.level_lines.add(line)

            lab = MathTex(f"n = {n}", font_size=14, color=ACCENT if lit else "#B9C7D8")
            lab.move_to([LADDER_LABEL_X, y, 0.0], aligned_edge=LEFT)
            self.level_labels.add(lab)

            val = MathTex(f"{e:.3f}\\,\\mathrm{{eV}}", font_size=14, color="#8FA3B8")
            val.move_to([LADDER_ENERGY_X, y, 0.0], aligned_edge=RIGHT)
            self.energy_labels.add(val)

        self.ladder = VGroup(self.level_lines, self.level_labels, self.energy_labels)

        # 电离极限（E = 0）
        self.ionization = Line(
            [LADDER_X0 - 0.16, LADDER_Y_TOP, 0.0],
            [LADDER_X1, LADDER_Y_TOP, 0.0],
            stroke_width=1.0,
            color=STEEL,
            stroke_opacity=0.45,
        )
        self.ladder.add(self.ionization)

        self.arrows = VGroup()
        self.play(Create(self.ladder), run_time=1.6)
        self.wait(2.2)

    # ─────────────────────── 子画面：光谱仪 ───────────────────────
    def _build_spectrometer(self, lines) -> None:
        strip = Rectangle(
            width=BAND_X1 - BAND_X0,
            height=BAND_H,
            stroke_width=1.0,
            stroke_color="#243047",
            fill_color="#0C1220",
            fill_opacity=1.0,
        ).move_to([(BAND_X0 + BAND_X1) / 2.0, BAND_Y, 0.0])

        self.band_axis = Line(
            [BAND_X0, AXIS_Y, 0.0], [BAND_X1, AXIS_Y, 0.0], stroke_width=1.0, color=STEEL
        ).set_opacity(0.7)

        self.band_ticks = VGroup()
        self.band_labels = VGroup()
        lam = LAM_MIN
        while lam <= LAM_MAX + 1e-6:
            x = lam_to_x(lam)
            self.band_ticks.add(
                Line([x, AXIS_Y, 0.0], [x, AXIS_Y - 0.10, 0.0], stroke_width=1.0, color=STEEL)
            )
            if int(round(lam)) % 100 == 0:
                txt = MathTex(
                    f"{int(round(lam))}\\,\\mathrm{{nm}}" if lam >= LAM_MAX else f"{int(round(lam))}",
                    font_size=13,
                    color="#8FA3B8",
                )
                txt.move_to([x, AXIS_Y - 0.26, 0.0])
                self.band_labels.add(txt)
            lam += 50.0

        self.spectral_lines = VGroup()
        for ln in lines:
            x = lam_to_x(ln["wavelength_nm"])
            glow = Line(
                [x, BAND_Y - BAND_H / 2, 0.0],
                [x, BAND_Y + BAND_H / 2, 0.0],
                stroke_width=9,
                color=ln["hex"],
                stroke_opacity=0.0,
            )
            sharp = Line(
                [x, BAND_Y - BAND_H / 2, 0.0],
                [x, BAND_Y + BAND_H / 2, 0.0],
                stroke_width=3.2,
                color=ln["hex"],
                stroke_opacity=0.0,
            )
            self.spectral_lines.add(VGroup(glow, sharp))

        self.band = VGroup(strip, self.band_axis, self.band_ticks, self.band_labels)

        self.play(FadeIn(strip), Create(self.band_axis), FadeIn(self.band_ticks), FadeIn(self.band_labels), run_time=1.4)
        self.wait(1.8)

    # ─────────────────────── 子画面：四次量子跃迁 ───────────────────────
    def _run_transitions(self, lines) -> None:
        for idx, ln in enumerate(lines):
            n = ln["n"]
            color = ln["hex"]
            lam = ln["wavelength_nm"]

            # 1) 激发：电子跃迁到更高的量子态（吸收光子，金色一闪）
            absorb = make_glow_dot(
                ORBIT_CENTER + orbit_radius(self.orbit_n.get_value())
                * np.array(
                    [
                        math.cos(self.theta.get_value()),
                        math.sin(self.theta.get_value()),
                        0.0,
                    ]
                ),
                radius=0.10,
                color=GOLD,
            )
            self.play(
                self.orbit_n.animate.set_value(float(n)),
                FadeIn(absorb),
                run_time=0.7,
                rate_func=EASE,
            )
            self.play(FadeOut(absorb), run_time=0.35)

            # 2) 电子沿轨道运动
            self.play(
                self.theta.animate.set_value(self.theta.get_value() + math.radians(38)),
                run_time=0.9,
                rate_func=EASE,
            )

            # 3) 能级阶梯上 n → 2 的跃迁箭头
            y_n = energy_to_y(float(physics.bohr_energy(n)))
            y_2 = energy_to_y(float(physics.bohr_energy(2)))
            arrow_x = LADDER_ARROW_X + (idx - 1.5) * 0.46   # 四条箭头分列，避免互相遮盖
            arrow = Arrow(
                [arrow_x, y_n, 0.0],
                [arrow_x, y_2, 0.0],
                buff=0.0,
                stroke_width=2.2,
                tip_length=0.16,
                color=color,
            )
            lvl_line = self.level_lines[n - 1]
            self.play(
                Create(arrow),
                lvl_line.animate.set_stroke(color=color, width=2.6),
                run_time=0.7,
                rate_func=EASE,
            )
            self.arrows.add(arrow)

            # 4) 电子跌落：量子跃迁（瞬时）
            flash = make_glow_dot(ORBIT_CENTER, radius=0.09, color="#FFFFFF")
            self.play(
                self.orbit_n.animate.set_value(2.0),
                FadeIn(flash),
                run_time=0.4,
                rate_func=rate_functions.ease_out_cubic,
            )
            self.play(FadeOut(flash), run_time=0.25)

            # 5) 波包光子飞向光谱仪
            start = ORBIT_CENTER + orbit_radius(2.0) * np.array(
                [math.cos(self.theta.get_value()), math.sin(self.theta.get_value()), 0.0]
            )
            end = np.array([lam_to_x(lam), BAND_Y, 0.0])
            photon = make_photon(color)
            tracker = ValueTracker(0.0)
            photon.add_updater(photon_updater(photon, start, end, color, tracker))
            self.add(photon)
            self.play(tracker.animate.set_value(1.0), run_time=1.5, rate_func=rate_functions.linear)
            photon.clear_updaters()
            self.remove(photon)

            # 6) 击中光谱仪：锐利发射谱线点亮
            impact = make_glow_dot(end, radius=0.12, color=color)
            glow_line, sharp_line = self.spectral_lines[idx]
            self.play(FadeIn(impact, scale=1.8), run_time=0.18)
            self.play(
                FadeOut(impact),
                glow_line.animate.set_stroke(opacity=0.28),
                sharp_line.animate.set_stroke(opacity=1.0),
                run_time=0.55,
                rate_func=EASE,
            )

            self.wait(1.5 + 0.4 * idx)


# ─────────────────────── 模块自检入口 ───────────────────────
if __name__ == "__main__":
    from manim import tempconfig

    with tempconfig({}):
        print(
            "balmer:",
            [(l["n"], round(l["wavelength_nm"], 2), l["hex"]) for l in physics.balmer_lines()],
        )
        print("energy->y:", [(n, round(energy_to_y(float(physics.bohr_energy(n))), 3)) for n in range(1, 7)])
        print("lambda->x:", [(l["n"], round(lam_to_x(l["wavelength_nm"]), 3)) for l in physics.balmer_lines()])
