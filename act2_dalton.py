# -*- coding: utf-8 -*-
"""
act2_dalton.py — Act 2 · 近代科学起点与实心台球原子（1661–1811）

分幕内容
--------
A 段（1661–1789）极简天平：波义耳与拉瓦锡打破四元素，两侧粒子重组而总质量严格守恒。
    反应：2 H2 + O2 -> 2 H2O。
    左侧反应物 4 个 H 原子 + 2 个 O 原子，右侧产物 4 个 H + 2 个 O，逐一对应。
    原子半径严格按相对质量的立方根定标（H 0.125 / C 0.286 / O 0.315 Manim 单位），
    质量守恒：4 x 1.008 + 2 x 15.999 = 36.03（两侧严格相等）。
    水分子采用真实 H-O-H 键角 104.5 度。
B 段（1803–1811）道尔顿实心台球原子 + 阿伏伽德罗的原子 / 分子之分：
    按严格整数比例组合出 H2O / CO / CO2 三种分子；结尾中央留下一颗实心球原子（铺垫 Act 3）。

Soundtrack Cue（配乐情绪与节拍建议）
  器乐音色：低音大提琴持续长音 + 钢片琴（celesta）颗粒音符 + 极轻的弓弦摩擦噪声；全段无鼓点。
  情绪弧线：怀疑与理性（A 段天平，冷峻克制）-> 秩序渐显（B 段分子排列，清澈庄严）
            -> 悬置（结尾中央孤立的实心球，未解的疑问）。
  节拍建议：0.0s 低音持续音进入，天平落定于约 2.6s；
            约 11.1s 守恒等式铭文浮现处加一记钢片琴泛音（第一落点）；
            约 15.5s 画面清空、时间条推进到 1811 时换拍进入 B 段；
            约 26.7s 分子键线与化学式落定为第二落点，约 29.1s 整数比铭文浮现；
            约 32.7s 中央孤球出现时音乐骤减为单音长延音，收束于约 39.6s。
  高潮卡点预估：11.1s / 29.1s；尾声 32.7s-39.6s 留白。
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
    PI,
    RIGHT,
    UP,
    AnimationGroup,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    Polygon,
    Rotate,
    Scene,
    Succession,
    VGroup,
    linear,
    rate_functions,
)

from common import (
    EASE,
    ERA_PALETTES,
    TEXT_SUB,
    apply_era,
    build_hud,
    chem,
    chem_inscription,
    close_to_black,
    cue,
    inscription,
    mix_colors,
    open_from_black,
    safe_report,
)
from vfx import (
    PURE_WHITE,
    STAMP_AMBER,
    STAMP_RED,
    card_in,
    history_card,
    make_counter,
    make_lens,
    make_shards_disc,
    make_stamp,
    pulse_rings,
    quote_card,
    roll_counter,
    shatter,
    zoom_through,
)

# ───────────────────────────── 时代色板（Era II） ─────────────────────────────
BG = ERA_PALETTES["II"]["bg"]
ACCENT = ERA_PALETTES["II"]["accent"]
STEEL = "#4FA3D1"
BRASS = "#E5A93C"
SILVER = "#C7D6E8"

# ───────────────────────────── 元素数据（真实相对原子质量） ─────────────────────────────
ATOM_MASS = {"H": 1.008, "C": 12.011, "O": 15.999}
ATOM_COLOR = {"H": SILVER, "C": BRASS, "O": STEEL}
# 半径 ∝ 质量^(1/3)（同密度实心球的严格几何关系），再整体放大 1.25 倍以适配画面
ATOM_RADIUS = {k: 0.110 * v ** (1.0 / 3.0) for k, v in ATOM_MASS.items()}

# ───────────────────────────── 天平几何 ─────────────────────────────
BEAM_Y = 0.75
PILLAR_TOP = 0.70
BASE_Y = -1.55
PAN_TOP = -0.55
PAN_BOT = -0.78
HANGER_X = 4.40
LEFT_PAN = (-6.00, -3.00)
RIGHT_PAN = (3.00, 6.00)
WATER_ANGLE = 104.5  # 真实 H-O-H 键角


def _sphere(sym: str, center) -> Circle:
    """实心原子球：实心填充 + 极克制的亮边描边。"""
    r = ATOM_RADIUS[sym]
    c = ATOM_COLOR[sym]
    return Circle(
        radius=r,
        color=c,
        fill_color=c,
        fill_opacity=1.0,
        stroke_color=mix_colors(c, "#FFFFFF", 0.42),
        stroke_width=1.0,
    ).move_to(np.asarray(center, dtype=float))


def _bond(p, q) -> Line:
    """化学键：细直连接线（球体压在其上，看起来只接触表面）。"""
    return Line(
        np.asarray(p, dtype=float),
        np.asarray(q, dtype=float),
        stroke_width=2.0,
        color=mix_colors(BG, ACCENT, 0.55),
    )


def _water_geometry(cx: float, cy: float):
    """真实水分子几何：O 在下，2 个 H 与竖直方向夹角 (180-104.5)/2。返回 (O, H1, H2)。"""
    d = ATOM_RADIUS["O"] + ATOM_RADIUS["H"]
    half = math.radians(WATER_ANGLE) / 2.0
    hx, hy = d * math.sin(half), d * math.cos(half)
    o = np.array([cx, cy, 0.0])
    return o, np.array([cx - hx, cy + hy, 0.0]), np.array([cx + hx, cy + hy, 0.0])


def _pair_row(x_start: float, pairs, gap_pair: float = 0.24, gap_inner: float = 0.07):
    """在水平带上依次排布若干"原子对"，返回四元组列表 (symbol, center, pair_idx, member_idx)。"""
    out = []
    x = x_start
    for pi, pair in enumerate(pairs):
        for i, sym in enumerate(pair):
            r = ATOM_RADIUS[sym]
            out.append((sym, np.array([x + r, PAN_TOP + r, 0.0]), pi, i))
            x += 2.0 * r + (gap_inner if i == 0 else 0.0)
        x += gap_pair
    return out


class SolidAtoms(Scene):
    """Act 2：天平上的质量守恒 -> 道尔顿的实心台球原子与分子。"""

    # ───────────────────────────── 构建 ─────────────────────────────
    def _make_balance(self) -> VGroup:
        beam = Line(
            [-6.15, BEAM_Y, 0.0], [6.15, BEAM_Y, 0.0],
            stroke_width=2.6, color=ACCENT,
        )
        pillar = Polygon(
            [-0.52, BASE_Y, 0.0], [0.52, BASE_Y, 0.0], [0.0, PILLAR_TOP, 0.0],
            color=mix_colors(BG, ACCENT, 0.50),
            fill_opacity=0.10,
            stroke_width=1.6,
        )
        base = Line(
            [-0.82, BASE_Y, 0.0], [0.82, BASE_Y, 0.0],
            stroke_width=1.6, color=mix_colors(BG, ACCENT, 0.38),
        )
        hang_l = Line(
            [-HANGER_X, BEAM_Y, 0.0], [-HANGER_X, PAN_TOP, 0.0],
            stroke_width=1.4, color=mix_colors(BG, ACCENT, 0.45),
        )
        hang_r = Line(
            [HANGER_X, BEAM_Y, 0.0], [HANGER_X, PAN_TOP, 0.0],
            stroke_width=1.4, color=mix_colors(BG, ACCENT, 0.45),
        )
        pan_l = Polygon(
            [LEFT_PAN[0], PAN_TOP, 0.0], [LEFT_PAN[1], PAN_TOP, 0.0],
            [LEFT_PAN[1] + 0.18, PAN_BOT, 0.0], [LEFT_PAN[0] - 0.18, PAN_BOT, 0.0],
            color=mix_colors(BG, ACCENT, 0.55), fill_opacity=0.16, stroke_width=1.5,
        )
        pan_r = Polygon(
            [RIGHT_PAN[0], PAN_TOP, 0.0], [RIGHT_PAN[1], PAN_TOP, 0.0],
            [RIGHT_PAN[1] - 0.18, PAN_BOT, 0.0], [RIGHT_PAN[0] + 0.18, PAN_BOT, 0.0],
            color=mix_colors(BG, ACCENT, 0.55), fill_opacity=0.16, stroke_width=1.5,
        )
        return VGroup(beam, pillar, base, hang_l, hang_r, pan_l, pan_r)

    def _make_highlight(self, center, radius: float) -> Circle:
        """实心球的高光点（模拟台球反射）。"""
        return Circle(
            radius=radius * 0.20,
            color="#FFFFFF",
            fill_opacity=0.50,
            stroke_width=0,
        ).move_to(
            np.asarray(center, dtype=float)
            + np.array([-radius * 0.36, radius * 0.38, 0.0])
        )

    # ───────────────────────────── 主流程 ─────────────────────────────
    def construct(self) -> None:
        apply_era(self, "II")
        plaque, bar = build_hud(
            2,
            "1661–1811 · 元素与实心原子",
            "Elements, Conservation & Solid Atoms",
            "II",
        )

        # ══════════════ A 段：天平 · 质量守恒 ══════════════
        balance = self._make_balance()
        open_from_black(self, FadeIn(plaque), FadeIn(bar), run_time=0.8)
        self.play(Create(balance), run_time=1.8, rate_func=EASE)
        self.wait(0.6)

        # --- 左侧托盘：反应物 2 H2 + O2（4 H + 2 O），共 36.03 ---
        left_specs = _pair_row(-5.85, [("H", "H"), ("H", "H"), ("O", "O")])
        reactants = VGroup(*[_sphere(sym, pos) for sym, pos, _, _ in left_specs])
        # 重组时：配对内部的两个原子背向散开（断键的镜像动作）
        left_spread = [
            np.array([pos[0] + (-0.09 if mi == 0 else 0.09), pos[1], 0.0])
            for _, pos, _, mi in left_specs
        ]
        self.play(FadeIn(reactants), run_time=0.9, rate_func=EASE)
        self.wait(0.5)

        # --- 右侧托盘：产物 2 H2O（同样的 4 H + 2 O），从画外飞入后散落 ---
        scatter = [
            ("H", np.array([3.30, -0.30, 0.0])),
            ("H", np.array([3.62, -0.46, 0.0])),
            ("O", np.array([4.12, -0.20, 0.0])),
            ("H", np.array([4.58, -0.44, 0.0])),
            ("H", np.array([4.90, -0.26, 0.0])),
            ("O", np.array([5.38, -0.42, 0.0])),
        ]
        edge_x = 6.30
        edge_y = [0.60, 0.28, -0.04, -0.36, -0.68, -1.00]
        starts = [np.array([edge_x, y, 0.0]) for y in edge_y]
        products = VGroup()
        for (sym, _), st in zip(scatter, starts):
            products.add(_sphere(sym, st))
        self.play(
            LaggedStart(
                *[
                    Succession(FadeIn(a, scale=0.6), a.animate.move_to(t))
                    for a, (_, t) in zip(products, scatter)
                ],
                lag_ratio=0.13,
            ),
            run_time=2.1,
            rate_func=EASE,
        )
        self.wait(0.5)

        # --- 重组：右侧 6 粒子聚成 2 个 H2O 分子，左侧原子对同时微微散开 ---
        a_o1, a_h1a, a_h1b = _water_geometry(3.92, PAN_TOP + ATOM_RADIUS["O"])
        a_o2, a_h2a, a_h2b = _water_geometry(5.08, PAN_TOP + ATOM_RADIUS["O"])
        targets = [a_o1, a_h1a, a_h1b, a_o2, a_h2a, a_h2b]
        bonds = VGroup(
            _bond(a_o1, a_h1a), _bond(a_o1, a_h1b),
            _bond(a_o2, a_h2a), _bond(a_o2, a_h2b),
        )
        self.play(
            *[a.animate.move_to(t) for a, t in zip(products, targets)],
            *[a.animate.move_to(t) for a, t in zip(reactants, left_spread)],
            Create(bonds),
            run_time=1.5,
            rate_func=EASE,
        )
        self.wait(2.0)

        # --- 核心揭示：质量守恒等式 + 局部放大镜 + 相对质量滚动 ---
        ins_a = inscription(
            r"\sum m_{\text{reactants}} = \sum m_{\text{products}}",
            font_size=26,
        )
        lens_mass = make_lens(
            products[2],
            center=[4.75, 1.75, 0.0],
            radius=0.85,
            scale=3.0,
            color=STEEL,
            connect=False,
        )
        mass_counter = make_counter(36.03, decimals=2, font_size=30, unit="u")
        mass_counter.move_to([0.55, 1.75, 0.0])
        # 注意：DecimalNumber.set_value 会重建数字的子物体（family 长度变化），
        # 因此读数的淡入必须先于滚动单独完成，不能与 roll_counter 同帧插值。
        self.play(
            FadeIn(ins_a),
            FadeIn(mass_counter, run_time=0.6),
            run_time=1.0,
            rate_func=EASE,
        )  # → 11.7
        self.play(
            FadeIn(lens_mass, run_time=0.6),
            roll_counter(
                mass_counter,
                0.0,
                36.03,
                run_time=1.1,
                scene=self,
                sound="blip",
            ),
            run_time=1.3,
        )  # → 13.0
        self.wait(1.2)  # → 14.2

        # ══════════════ 清场 → 旧观念崩塌 → 年代推进到 1811 ══════════════
        stamp_old = make_stamp("四元素崩塌", color=STAMP_RED, font_size=32)
        stamp_old.move_to([0.0, 1.75, 0.0])
        ring_old = pulse_rings(
            [0.0, 1.75, 0.0],
            color=STAMP_RED,
            n=2,
            r0=0.12,
            r1=1.05,
            stroke=2.8,
            run_time=0.8,
        )
        shards_old = make_shards_disc(
            center=[0.0, 1.55, 0.0],
            radius=1.00,
            rings=3,
            sectors=9,
            color=STEEL,
            fill_opacity=0.16,
            stroke_width=1.4,
        )
        cue(self, "stamp", dt=0.0)
        self.play(
            FadeOut(VGroup(balance, reactants, products, bonds)),
            FadeOut(ins_a),
            FadeOut(lens_mass),
            FadeOut(mass_counter),
            AnimationGroup(
                FadeIn(
                    stamp_old,
                    scale=0.45,
                    run_time=0.45,
                    rate_func=rate_functions.ease_out_back,
                ),
                ring_old,
            ),
            run_time=1.2,
        )  # → 15.4
        self.play(
            shatter(
                shards_old,
                center=[0.0, 1.55, 0.0],
                spread=1.1,
                spin=1.6,
                scene=self,
                sound="crack",
            ),
            FadeOut(stamp_old, run_time=0.5),
            run_time=0.9,
        )  # → 16.3
        stamp_new = make_stamp("质量守恒", color=STAMP_AMBER, font_size=32)
        stamp_new.move_to([0.0, 1.75, 0.0])
        ring_new = pulse_rings(
            [0.0, 1.75, 0.0],
            color=STAMP_AMBER,
            n=2,
            r0=0.12,
            r1=1.05,
            stroke=2.8,
            run_time=0.8,
        )
        cue(self, "chime", dt=0.0)
        self.play(
            AnimationGroup(
                FadeIn(
                    stamp_new,
                    scale=0.45,
                    run_time=0.45,
                    rate_func=rate_functions.ease_out_back,
                ),
                ring_new,
            ),
            run_time=0.8,
        )  # → 17.1
        card_dalton = history_card(
            "1811",
            "道尔顿",
            "John Dalton",
            "1766 – 1844",
            "曼彻斯特",
            era="II",
            big_size=58,
        )
        # 历史锚点放在画面右侧：中央留给实心原子球，避免文字与图形重叠
        card_dalton.move_to([3.55, 0.85, 0.0])
        self.play(
            *bar.transition_to(2, label="1811"),
            card_in(card_dalton),
            run_time=1.3,
        )  # → 18.4

        # ══════════════ B 段：实心台球原子 · 原子与分子 ══════════════
        # 大球：道尔顿的实心原子（高光缓慢环绕），先居中出现
        big_center = ORIGIN.copy()
        big_ball = _sphere("O", big_center).scale(0.85 / ATOM_RADIUS["O"])
        big_hl = self._make_highlight(big_center, 0.85)
        self.play(
            FadeIn(big_ball),
            FadeIn(big_hl),
            FadeOut(card_dalton),
            FadeOut(stamp_new),
            run_time=0.9,
            rate_func=EASE,
        )  # → 19.3
        self.play(
            Rotate(big_hl, angle=2 * PI, about_point=big_center),
            run_time=2.2,
            rate_func=linear,
        )  # → 21.5
        self.wait(0.4)  # → 21.9

        # 三种分子的几何（H2O / CO / CO2），严格整数比
        b_o, b_h1, b_h2 = _water_geometry(-3.60, 0.30)
        co_d = ATOM_RADIUS["C"] + ATOM_RADIUS["O"]
        co_c = np.array([-co_d / 2.0, 0.30, 0.0])
        co_o = np.array([co_d / 2.0, 0.30, 0.0])
        co2_c = np.array([3.60, 0.30, 0.0])
        co2_d = ATOM_RADIUS["C"] + ATOM_RADIUS["O"]
        co2_o1 = np.array([3.60 - co2_d, 0.30, 0.0])
        co2_o2 = np.array([3.60 + co2_d, 0.30, 0.0])

        incoming = [
            ("H", b_h1, np.array([-6.40, 1.30, 0.0])),
            ("H", b_h2, np.array([-6.40, 0.20, 0.0])),
            ("C", co_c, np.array([-1.40, -2.20, 0.0])),
            ("O", co_o, np.array([1.40, -2.20, 0.0])),
            ("C", co2_c, np.array([3.60, 2.35, 0.0])),
            ("O", co2_o1, np.array([6.30, 1.30, 0.0])),
            ("O", co2_o2, np.array([6.30, 0.20, 0.0])),
        ]
        movers = VGroup()
        for sym, tgt, st in incoming:
            movers.add(_sphere(sym, st))
        self.play(
            LaggedStart(
                *[
                    Succession(FadeIn(a, scale=0.6), a.animate.move_to(t))
                    for a, (sym, t, st) in zip(movers, incoming)
                ],
                lag_ratio=0.11,
            ),
            run_time=2.2,
            rate_func=EASE,
        )
        self.wait(0.3)

        # 尺度穿刺：宏观台球 → 原子核 → 落到氧原子
        # zoom_through 会把 scene.mobjects 里的每个对象一起放大。
        # 注意：.animate 播放后场景中的分子已是副本，无法用 movers 的身份 exclude，
        # 因此按「除球与 HUD 外全部临时移出场景」的方式保护分子。
        protected = [
            m
            for m in self.mobjects
            if m is not plaque and m is not bar and m is not big_ball and m is not big_hl
        ]
        for m in protected:
            self.remove(m)
        self.play(
            *zoom_through(
                self,
                center=ORIGIN,
                factor=3.2,
                run_time=0.8,
                peak=0.55,
                exclude=[plaque, bar],
            ),
            run_time=0.8,
        )  # → 25.2
        self.add(*protected)

        # 大球收缩为 H2O 中的氧原子（补偿上面 3.2 倍的尺度穿刺）
        self.play(
            big_ball.animate.scale(ATOM_RADIUS["O"] / 0.85 / 3.2).move_to(b_o),
            big_hl.animate.scale(ATOM_RADIUS["O"] / 0.85 / 3.2).move_to(
                b_o + np.array([-ATOM_RADIUS["O"] * 0.36, ATOM_RADIUS["O"] * 0.38, 0.0])
            ),
            run_time=1.2,
            rate_func=EASE,
        )  # → 26.4
        self.wait(0.4)  # → 26.8

        # 化学键与化学式标签
        bonds_b = VGroup(
            _bond(b_o, b_h1), _bond(b_o, b_h2),
            _bond(co_c, co_o),
            _bond(co2_c, co2_o1), _bond(co2_c, co2_o2),
        )
        labels = VGroup(
            chem(r"\ce{H2O}", font_size=19, color=TEXT_SUB).move_to([-3.60, -0.45, 0.0]),
            chem(r"\ce{CO}", font_size=19, color=TEXT_SUB).move_to([0.0, -0.45, 0.0]),
            chem(r"\ce{CO2}", font_size=19, color=TEXT_SUB).move_to([3.60, -0.45, 0.0]),
        )
        self.play(Create(bonds_b), FadeIn(labels), run_time=1.1, rate_func=EASE)
        self.wait(2.0)  # → 29.9

        # --- 整数比铭文：阿伏伽德罗的原子 / 分子之分 ---
        ins_b = chem_inscription(r"\ce{H2O} = 2\,\text{H} + \ce{O}", font_size=30)
        self.play(FadeIn(ins_b), run_time=1.0, rate_func=EASE)
        self.wait(1.4)  # → 32.3

        # ══════════════ 结尾：中央留下一颗实心球原子（铺垫 Act 3）══════════════
        final_ball = _sphere("O", ORIGIN).scale(0.80 / ATOM_RADIUS["O"])
        final_hl = self._make_highlight(ORIGIN, 0.80)
        self.play(
            FadeOut(VGroup(movers, big_ball, big_hl, bonds_b, labels)),
            FadeOut(ins_b),
            FadeIn(final_ball),
            FadeIn(final_hl),
            run_time=1.4,
            rate_func=EASE,
        )
        quote_avog = quote_card(
            "分子是物质存在的最小单位",
            "molecule — the smallest particle of a substance",
            color=TEXT_SUB,
            size=30,
        )
        quote_avog.move_to([0.0, 1.95, 0.0])
        self.play(
            Rotate(final_hl, angle=2 * PI, about_point=ORIGIN),
            FadeIn(quote_avog, run_time=0.8),
            run_time=2.2,
            rate_func=linear,
        )  # → 35.9
        self.wait(2.0)  # → 37.9

        print(
            "SAFE:",
            safe_report(plaque, bar, ins_a, ins_b, balance, labels, final_ball),
        )
        close_to_black(
            self,
            FadeOut(VGroup(plaque, bar, final_ball, final_hl)),
            FadeOut(quote_avog),
            run_time=0.9,
        )  # → 38.8


if __name__ == "__main__":
    SolidAtoms().render()
