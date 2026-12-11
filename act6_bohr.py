# -*- coding: utf-8 -*-
"""
act6_bohr.py — Act 6 · 量子跃迁与氢原子光谱（1913）  [V3]
              Bohr Quantized Orbits & Balmer Spectrum  [2D · Era III]

内容：
  * n = 1…6 分立量子态的同心圆轨道（半径 r_n = n² a₀，数值取自 physics.bohr_radius）
  * 右侧能级阶梯（高度由 physics.bohr_energy(n) = −13.6 eV/n² 真实映射，
    为保证 n=4,5,6 三个邻近能级可读，纵向采用 log(−E) 压缩并在右侧直接标注真实 eV 数值）
    V3 修复：n=6 能级线原本与 E=0 电离极限线完全重合（同 y），画面上只剩一条线，
    读起来像「n=6 就是电离极限」——科学误读。现将能级映射上限压到 LADDER_LEVEL_TOP=2.08，
    电离极限线保持在 2.45，二者拉开 0.37，并在右侧标注 E = 0。
  * 电子由 n = 3,4,5,6 → 2 跃迁时释放波包光子，颜色严格取自 physics.balmer_lines()
    （Hα #FF2A2A / Hβ #00E5FF / Hγ #3B4BFF / Hδ #7A28FF）
  * 底部光谱仪：暗色光谱带 + 真实波长刻度，四条锐利发射谱线按 656.28 / 486.14 /
    434.05 / 410.18 nm 线性映射落在谱带上
    V3 修复：整个谱带 / 坐标轴 / 刻度标签上抬 0.55，给上移后的底部铭文让出净空。

V3 爆点（时间码按新实现重算）
  · 原子尺度 → 光谱尺度缩放穿刺     ≈ 00:08.4   ← cue: whoosh
  · 玻尔量子轨道「一束光柱」射向谱带 ≈ 00:21.7 起 ×4
  · 谱线定格（chime ×4）           ≈ 00:23.4 / 00:31.3 / 00:39.4 / 00:47.0
  · 玻尔历史锚点卡片               首次 n→2 跌落后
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
    UP,
    AnimationGroup,
    Arrow,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    Line,
    MathTex,
    Rectangle,
    Scene,
    VGroup,
    ValueTracker,
    linear,
    rate_functions,
)

import physics
from common import (
    EASE,
    apply_era,
    build_hud,
    close_to_black,
    cue,
    en_text,
    inscription,
    make_glow_dot,
    open_from_black,
    safe_report,
)
from vfx import (
    STAMP_AMBER,
    camera_shake,
    card_in,
    history_card,
    make_counter,
    make_lens,
    pulse_rings,
    quote_card,
    roll_counter,
    zoom_through,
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
LADDER_LEVEL_TOP = 2.08     # n=6 能级顶；与 E=0 电离极限（2.45）拉开 0.37
LADDER_ARROW_X = 3.20

# 光谱带（下方）—— V3：整体上抬 0.55
BAND_LIFT = 0.55
BAND_X0, BAND_X1 = -6.20, 0.90
BAND_Y = -1.95 + BAND_LIFT
BAND_H = 0.46
AXIS_Y = -2.32 + BAND_LIFT
LAM_MIN, LAM_MAX = 400.0, 700.0
LENS_CENTER = np.array([1.35, 1.30, 0.0])   # 局部放大镜中心


def orbit_radius(n: float) -> float:
    """玻尔轨道半径（场景单位）：r_n = n² a₀，取自 physics.bohr_radius。"""
    return ORBIT_SCALE * float(physics.bohr_radius(n))


def energy_to_y(energy_ev: float) -> float:
    """能级高度：真实能量 → 画面纵坐标。

    纵向采用 log(−E) 压缩（单调，源自真实 bohr_energy 数值），
    否则 n = 4,5,6 三个能级（−0.850 / −0.544 / −0.378 eV）在等能量轴上会挤成一条线，
    标注将互相重叠；压缩后在每条能级右侧直接给出真实 eV 数值。
    V3：映射上限改为 LADDER_LEVEL_TOP，与 E=0 电离极限线分离，避免两条线重叠造成误读。
    """
    lo = math.log(-float(physics.bohr_energy(N_LEVELS)))
    hi = math.log(-float(physics.bohr_energy(1)))
    t = (math.log(-float(energy_ev)) - lo) / (hi - lo)
    return LADDER_LEVEL_TOP - t * (LADDER_LEVEL_TOP - LADDER_Y_BOT)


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


def make_light_column(x: float, color: str) -> VGroup:
    """「一束光柱」：从跃迁高度（轨道平面）垂直射向谱带的一道竖直光束。

    用三层递减不透明度的竖线叠出柔边；上端在轨道平面 y，下端在谱带中心。
    """
    top_y = float(ORBIT_CENTER[1])
    col = VGroup()
    for width, op in ((26.0, 0.05), (16.0, 0.10), (5.0, 0.34)):
        col.add(
            Line([x, BAND_Y, 0.0], [x, top_y, 0.0],
                 stroke_width=width, color=color).set_opacity(op)
        )
    col.set_z_index(9)
    return col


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
        self.plaque = plaque
        self.bar = bar
        open_from_black(self, FadeIn(plaque, shift=DOWN * 0.12), FadeIn(bar), run_time=0.8)

        lines = physics.balmer_lines()          # n=3,4,5,6 → 2，真实波长与 HEX 色值
        self._build_orbits()
        self._build_ladder()
        self._build_spectrometer(lines)
        self._run_transitions(lines)

        # ── 收尾铭文与金句定格 ──
        self.inscription_delta = inscription(r"\Delta E = h\nu = \frac{hc}{\lambda}", font_size=15)
        self.quote = quote_card(
            "原子也有自己的乐谱", "Every atom plays its own spectrum.",
            color="#F2F6FC", size=30,
        )
        self.quote.move_to([-0.20, 1.35, 0.0])
        self.play(FadeIn(self.inscription_delta), run_time=1.0)
        cue(self, "shimmer", dt=0.0)
        self.play(FadeIn(self.quote, shift=UP * 0.12), run_time=0.9)
        self.wait(1.9)

        print("SAFE:", safe_report(plaque, bar, self.inscription_delta, self.quote))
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
                    self.quote,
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

        # 能级铭文（font_size 15 → 高度 0.320 ≤ 0.36，满足 V3 铭文带高度上限）
        self.inscription_energy = inscription(r"E_n = -\frac{13.6\,\mathrm{eV}}{n^2}", font_size=15)
        self.play(FadeIn(self.inscription_energy), run_time=1.0)

        # ── V3：原子尺度 → 光谱尺度（缩放穿刺，替换原 2.8 s 纯静止 wait）──
        self.electron.suspend_updating()
        zoom_targets = (self.orbits, self.nucleus, self.electron)
        saved = [m.copy() for m in zoom_targets]
        self.play(
            *zoom_through(
                self, center=ORBIT_CENTER, factor=5.0, run_time=0.95,
                color=ACCENT, peak=0.55, exclude=(self.plaque, self.bar, self.inscription_energy),
            ),
            run_time=0.95,
        )
        for m, sv in zip(zoom_targets, saved):
            m.become(sv)
        self.electron.resume_updating()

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

        # 电离极限（E = 0）—— 与 n=6 能级线拉开（LADDER_LEVEL_TOP = 2.08 vs 2.45）
        self.ionization = Line(
            [LADDER_X0 - 0.16, LADDER_Y_TOP, 0.0],
            [LADDER_X1, LADDER_Y_TOP, 0.0],
            stroke_width=1.0,
            color=STEEL,
            stroke_opacity=0.45,
        )
        self.ionization_label = MathTex("E = 0", font_size=14, color="#8FA3B8")
        self.ionization_label.move_to([LADDER_ENERGY_X, LADDER_Y_TOP, 0.0], aligned_edge=RIGHT)
        self.ladder.add(self.ionization, self.ionization_label)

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
                stroke_width=5,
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
        self.lens = None
        self.lam_counter = None
        self.de_counter = None
        self.card = None
        self.readout_labels = VGroup()
        prev_lam, prev_de = 0.0, 0.0

        for idx, ln in enumerate(lines):
            n = ln["n"]
            color = ln["hex"]
            lam = ln["wavelength_nm"]
            # physics.photon_energy(n, 2) 返回的是 E₂ − Eₙ（向下跃迁为负），
            # 画面要表达「释放的光子能量」，取其绝对值 = Eₙ − E₂（正值，与 ΔE = hν 一致）
            de_ev = abs(float(ln["energy_ev"]))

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

            # 4) 电子跌落：量子跃迁（瞬时）—— V3：琥珀金脉冲波纹 + 轻微抖动
            flash = make_glow_dot(ORBIT_CENTER, radius=0.09, color="#FFFFFF")
            cue(self, "blip", dt=0.0)
            self.play(
                self.orbit_n.animate.set_value(2.0),
                FadeIn(flash),
                pulse_rings(ORBIT_CENTER, color=STAMP_AMBER, n=2, r0=0.16, r1=0.85,
                            run_time=0.40),
                camera_shake(self, amp=0.016, run_time=0.24, seed=41 + idx),
                run_time=0.40,
            )
            self.play(FadeOut(flash), run_time=0.25)

            # 4b) V3：首次跌落后给玻尔历史锚点卡片
            if idx == 0:
                self.card = history_card(
                    "1913", "玻尔", "Niels Bohr", "1885 – 1962", "哥本哈根", era=ERA
                )
                self.card.align_to(np.array([-1.50, 0.0, 0.0]), LEFT)
                self.card.align_to(np.array([0.0, 2.25, 0.0]), UP)
                cue(self, "shimmer", dt=0.0)
                self.play(card_in(self.card), run_time=0.62)

            # 5) 波包光子飞向光谱仪 —— V3：同时降下一道「光柱」
            start = ORBIT_CENTER + orbit_radius(2.0) * np.array(
                [math.cos(self.theta.get_value()), math.sin(self.theta.get_value()), 0.0]
            )
            end = np.array([lam_to_x(lam), BAND_Y, 0.0])
            photon = make_photon(color)
            tracker = ValueTracker(0.0)
            photon.add_updater(photon_updater(photon, start, end, color, tracker))
            self.add(photon)
            column = make_light_column(float(end[0]), color)
            self.add(column)
            flight = 1.9 if idx == 0 else 1.5
            self.play(
                tracker.animate.set_value(1.0),
                GrowFromEdge(column, np.array([float(end[0]), float(ORBIT_CENTER[1]), 0.0])),
                run_time=flight,
                rate_func=linear,
            )
            photon.clear_updaters()
            self.remove(photon)

            # 6) 击中光谱仪：锐利发射谱线点亮（细谱线，不再是 1.8 单位宽的红球）
            impact = make_glow_dot(end, radius=0.05, color=color, halos=1)
            glow_line, sharp_line = self.spectral_lines[idx]
            cue(self, "ping", dt=0.0)
            self.play(
                FadeIn(impact, run_time=0.18),
                pulse_rings(end, color=color, n=2, r0=0.08, r1=0.42, run_time=0.55),
                camera_shake(self, amp=0.018, run_time=0.28, seed=51 + idx),
                run_time=0.55,
            )
            cue(self, "chime", dt=0.0)
            self.play(
                FadeOut(impact),
                FadeOut(column),
                glow_line.animate.set_stroke(opacity=0.26),
                sharp_line.animate.set_stroke(opacity=1.0),
                run_time=0.55,
                rate_func=EASE,
            )

            # 7) V3：局部放大镜 + λ / ΔE 数值滚动读数（首拍建立，后续逐拍更新）
            if idx == 0:
                sharp_src = sharp_line.copy().set_opacity(1.0)
                self.lens = make_lens(
                    sharp_src, center=LENS_CENTER, radius=0.80, scale=2.4, color=ACCENT
                )
                self.lam_counter = make_counter(0.0, decimals=2, font_size=26,
                                                color=ACCENT, unit="nm")
                self.lam_counter.move_to([5.35, -1.38, 0.0])
                self.de_counter = make_counter(0.0, decimals=3, font_size=26,
                                               color=ACCENT, unit="eV")
                self.de_counter.move_to([5.35, -2.14, 0.0])
                lam_lab = en_text("WAVELENGTH", font_size=12, color="#9AA7B8")
                lam_lab.move_to([5.35, -1.00, 0.0])
                de_lab = en_text("PHOTON ENERGY", font_size=12, color="#9AA7B8")
                de_lab.move_to([5.35, -1.76, 0.0])
                self.readout_labels = VGroup(lam_lab, de_lab)
                self.play(
                    FadeIn(self.lens),
                    FadeIn(self.lam_counter),
                    FadeIn(self.de_counter),
                    FadeIn(self.readout_labels),
                    run_time=0.55,
                )
            else:
                # 放大镜内容随当前谱线联动更新
                new_content = sharp_line.copy().set_opacity(1.0)
                new_content.scale(2.4)
                new_content.move_to(LENS_CENTER)
                self.lens[2].become(new_content)

            self.play(
                roll_counter(self.lam_counter, prev_lam, float(lam), run_time=0.6),
                roll_counter(self.de_counter, prev_de, de_ev, run_time=0.6),
                run_time=0.6,
            )
            prev_lam, prev_de = float(lam), de_ev

            self.wait(1.0 + 0.35 * idx)

        # 读数面板、放大镜与历史卡片退场（历史卡片必须先退，否则与片尾金句叠字）
        self.play(
            FadeOut(self.lens),
            FadeOut(self.lam_counter),
            FadeOut(self.de_counter),
            FadeOut(self.readout_labels),
            FadeOut(self.card),
            run_time=0.45, rate_func=EASE,
        )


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
