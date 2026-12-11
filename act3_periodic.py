# -*- coding: utf-8 -*-
"""
act3_periodic.py — Act 3 · 隐秘的周期秩序（1869 · 门捷列夫）

分幕内容
--------
1. 简化的周期表骨架（8 列主族：1、2、13-18；4 个周期），实心原子按相对质量由轻到重
   飞入各自格位——物质被"排序"，同族元素同色相、同列对齐。
2. 关键未知元素空位：类铝（Ga, 1875）与类硅（Ge, 1886）以虚线呼吸脉动，随后被新发现的
   元素填补（虚线圆 -> 实心球 + 元素符号）。
3. 一道周期光波自左向右扫过矩阵，扫过时同族元素同步亮起再回落。
4. 无声悬念：性质为何周期性重复？答案藏在"实心球"内部——从矩阵中取出一颗实心原子
   （碳）放大到中央，其余淡出；球体内部保持实心、无结构的沉默。

Soundtrack Cue（配乐情绪与节拍建议）
  器乐音色：合成器持续低音脉冲（每拍一次轻微的滤波扫频）+ 钟琴（bell-like FM）短音阶，
            叠加极轻的弓弦；无鼓点、无贝斯。
  情绪弧线：秩序感建立（原子归位）-> 悬念与期待（虚线空位呼吸）-> 被解答的惊喜
            （Ga/Ge 填补）-> 悬置未解（推入实心球后的沉默）。
  节拍建议：0.0-0.8s 开场光爆；0.8-2.6s 骨架显形；
            3.0-7.6s 原子从外围收拢、按相对质量由轻到重归位（起点错开，不再叠影）；
            8.6-9.5s 虚线空位（类铝 / 类硅）出现，9.8-12.8s 完成一整次吸气-呼气，配紧张弦乐泛音；
            13.4-15.0s Ga/Ge 填补为第一落点，15.0-15.8s 落下「预言成真」印章（stamp + chime）；
            16.4-17.4s 周期律公式浮现，18.0-19.8s 金句定格；
            20.6-27.1s 周期光波扫过（逐族列点亮 + 画中画放大镜），脉冲低音随扫速逐列加强
            （此段为全段高潮）；
            29.1-30.7s 其余元素淡出，31.1-33.7s 推入实心球；
            33.7-34.5s 落下「实心原子」印章（为 act4 埋伏笔）；38.9-40.5s 音乐只剩单音长延音。
  高潮卡点预估：13.4-15.8s（填补 + 印章）与 20.6-27.1s（光波扫描段）；尾声 38.9-41.9s 留白。
  终版预估时长：41.9s（V3 预览档）。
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
    Circle,
    Create,
    DashedVMobject,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    Rectangle,
    Rotate,
    Scene,
    Succession,
    ValueTracker,
    VGroup,
    linear,
)

from common import (
    EASE,
    ERA_PALETTES,
    TEXT_SUB,
    apply_era,
    breathe,
    build_hud,
    clear_updaters_recursive,
    close_to_black,
    cue,
    en_text,
    inscription,
    make_dashed_circle,
    mix_colors,
    open_from_black,
    q,
    safe_report,
)
from vfx import (
    STAMP_AMBER,
    make_lens,
    make_stamp,
    pulse_rings,
    quote_card,
    scan_highlight,
    stamp_slam,
)

# ───────────────────────────── 时代色板（Era II） ─────────────────────────────
BG = ERA_PALETTES["II"]["bg"]
ACCENT = ERA_PALETTES["II"]["accent"]
BRASS = "#E5A93C"

# 同族元素同色相：8 列主族的克制色阶（黄铜金 -> 淡紫银）
GROUP_COLORS = [
    "#E5A93C",  # 族 1  碱金属
    "#C9B98C",  # 族 2  碱土金属
    "#9CCAC4",  # 族 13 硼族
    "#7FBFBE",  # 族 14 碳族
    "#6FA8C6",  # 族 15 氮族
    "#7C93C4",  # 族 16 氧族
    "#8A85BE",  # 族 17 卤素
    "#A79CC4",  # 族 18 稀有气体
]

# ───────────────────────────── 元素数据 ─────────────────────────────
# (符号, 原子序数, 相对原子质量, 族列 0-7, 周期 1-4)
ELEMENTS = [
    ("H", 1, 1.008, 0, 1),
    ("He", 2, 4.003, 7, 1),
    ("Li", 3, 6.94, 0, 2),
    ("Be", 4, 9.012, 1, 2),
    ("B", 5, 10.81, 2, 2),
    ("C", 6, 12.011, 3, 2),
    ("N", 7, 14.007, 4, 2),
    ("O", 8, 15.999, 5, 2),
    ("F", 9, 18.998, 6, 2),
    ("Ne", 10, 20.180, 7, 2),
    ("Na", 11, 22.990, 0, 3),
    ("Mg", 12, 24.305, 1, 3),
    ("Al", 13, 26.982, 2, 3),
    ("Si", 14, 28.085, 3, 3),
    ("P", 15, 30.974, 4, 3),
    ("S", 16, 32.06, 5, 3),
    ("Cl", 17, 35.45, 6, 3),
    ("Ar", 18, 39.948, 7, 3),
    ("K", 19, 39.098, 0, 4),
    ("Ca", 20, 40.078, 1, 4),
]
# 门捷列夫预言的空位（1875 / 1886 年被发现）
PREDICTED = [
    ("Ga", 31, 69.723, 2, 4),
    ("Ge", 32, 72.630, 3, 4),
]

# ───────────────────────────── 版面几何 ─────────────────────────────
COL_X = [-4.20, -3.15, -1.05, 0.00, 1.05, 2.10, 3.15, 4.20]  # 族 1,2 | 空档 | 族 13..18
ROW_Y = [1.68, 0.76, -0.16, -1.08]  # 周期 1..4
CELL_W, CELL_H = 0.98, 0.84
TABLE_CY = (ROW_Y[0] + ROW_Y[-1]) / 2.0
SPHERE_DY = 0.15
LABEL_DY = -0.24


def atom_radius(mass: float) -> float:
    """元素球半径 ∝ 相对原子质量的立方根（同密度实心球）。"""
    return 0.065 + 0.020 * mass ** (1.0 / 3.0)


class PeriodicOrder(Scene):
    """Act 3：实心原子飞入周期矩阵 -> 周期光波 -> 推入实心球的悬念。"""

    # ───────────────────────────── 构建 ─────────────────────────────
    def _cell_center(self, col: int, row: int):
        return np.array([COL_X[col], ROW_Y[row - 1], 0.0])

    def _make_element(self, sym: str, mass: float, col: int, row: int, start=None):
        """一个元素单元：实心球 + 元素符号标签（标签初始透明）。"""
        center = self._cell_center(col, row)
        r = atom_radius(mass)
        color = GROUP_COLORS[col]
        if start is None:
            start = center + np.array([0.0, SPHERE_DY, 0.0])
        sphere = Circle(
            radius=r,
            color=color,
            fill_color=color,
            fill_opacity=1.0,
            stroke_color=mix_colors(color, "#FFFFFF", 0.40),
            stroke_width=0.9,
        ).move_to(start)
        label = en_text(sym, font_size=13, color=TEXT_SUB).move_to(
            center + np.array([0.0, LABEL_DY, 0.0])
        )
        label.set_opacity(0.0)
        return VGroup(sphere, label)

    # ───────────────────────────── 主流程 ─────────────────────────────
    def construct(self) -> None:
        apply_era(self, "II")
        plaque, bar = build_hud(
            3,
            "1869 · 隐秘的周期秩序",
            "Mendeleev's Periodic Order",
            "II",
        )
        rng = np.random.default_rng(42)

        # ── 1. 周期表骨架（只画有元素 / 空位的格）──
        cells = VGroup()
        cell_centers = {}
        for sym, z, mass, col, row in ELEMENTS + PREDICTED:
            c = self._cell_center(col, row)
            cell_centers[(sym, col, row)] = c
            cells.add(
                Rectangle(
                    width=CELL_W,
                    height=CELL_H,
                    color=mix_colors(BG, ACCENT, 0.38),
                    fill_opacity=0.0,
                    stroke_width=1.0,
                ).move_to(c)
            )

        open_from_black(self, FadeIn(plaque), FadeIn(bar), run_time=0.8)
        self.play(Create(cells), run_time=1.8, rate_func=EASE)
        self.wait(0.4)

        # ── 2. 原子按相对质量由轻到重，从中央的"未分类物质"飞入各自格位 ──
        known = sorted(ELEMENTS, key=lambda e: e[2])
        groups = {}
        movers = VGroup()
        flights = []
        for sym, z, mass, col, row in known:
            # 每个原子从「自己格位方向的外圈」出发，沿径向收拢——
            # 起点分布在外围椭圆上（|x| <= 6.0, y ∈ [-2.05, 2.65]），
            # 避免 20 个球在原点叠成一团。
            cell = self._cell_center(col, row)
            direction = np.array([cell[0], cell[1] - TABLE_CY, 0.0])
            norm = float(np.linalg.norm(direction))
            if norm < 1e-6:
                direction = np.array([1.0, 0.0, 0.0])
            else:
                direction = direction / norm
            jitter = np.array(
                [
                    rng.uniform(-0.14, 0.14),
                    rng.uniform(-0.10, 0.10),
                    0.0,
                ]
            )
            start = np.array(
                [
                    direction[0] * 6.00 + jitter[0],
                    TABLE_CY + direction[1] * 2.35 + jitter[1],
                    0.0,
                ]
            )
            grp = self._make_element(sym, mass, col, row, start=start)
            groups[sym] = grp
            movers.add(grp)
            flights.append(
                Succession(
                    FadeIn(grp[0], scale=0.6, run_time=0.5),
                    grp[0].animate.move_to(
                        self._cell_center(col, row) + np.array([0.0, SPHERE_DY, 0.0])
                    ),
                    grp[1].animate.set_opacity(1.0),
                )
            )
        self.play(LaggedStart(*flights, lag_ratio=0.08), run_time=4.6, rate_func=EASE)
        self.wait(1.0)

        # ── 3. 关键未知元素空位：类铝 / 类硅，虚线呼吸 ──
        dash_color = mix_colors(BG, BRASS, 0.85)
        dashes = VGroup()
        questions = VGroup()
        for sym, z, mass, col, row in PREDICTED:
            c = self._cell_center(col, row) + np.array([0.0, SPHERE_DY, 0.0])
            dashes.add(
                make_dashed_circle(
                    radius=atom_radius(mass) * 1.25,
                    color=dash_color,
                    num_dashes=q(18, 30),
                    stroke_width=1.6,
                    center=c,
                )
            )
            questions.add(en_text("?", font_size=15, color=dash_color).move_to(c))
        self.play(FadeIn(dashes), FadeIn(questions), run_time=0.9, rate_func=EASE)
        self.wait(0.3)
        self.play(
            breathe(dashes[0], scale=1.12, run_time=3.0),
            breathe(dashes[1], scale=1.12, run_time=3.0),
            run_time=3.0,
            rate_func=linear,
        )
        self.wait(0.6)

        # ── 4. 新发现的元素填补空位（虚线圆 -> 实心球 + 符号）──
        filled = VGroup()
        for sym, z, mass, col, row in PREDICTED:
            grp = self._make_element(sym, mass, col, row)
            groups[sym] = grp
            filled.add(grp)
        self.play(
            FadeOut(dashes),
            FadeOut(questions),
            FadeIn(filled[0][0]),
            filled[0][1].animate.set_opacity(1.0),
            FadeIn(filled[1][0]),
            filled[1][1].animate.set_opacity(1.0),
            run_time=1.6,
            rate_func=EASE,
        )

        # ── 预言成真：琥珀金印章 + 脉冲波纹（cue: stamp + chime）──
        stamp = make_stamp("预言成真", None, color=STAMP_AMBER, font_size=34)
        stamp.move_to([0.0, -2.07, 0.0])
        cue(self, "chime", dt=0.34)
        self.play(
            stamp_slam(self, stamp, run_time=0.46, shake=0.03, rings=False, sound="stamp"),
            pulse_rings(
                point=np.array([-1.05, -0.93, 0.0]),
                color=STAMP_AMBER,
                n=3,
                r0=0.15,
                r1=0.95,
                run_time=0.80,
            ),
        )
        self.play(FadeOut(stamp), run_time=0.6, rate_func=EASE)

        # ── 5. 核心揭示：门捷列夫的周期律 ──
        ins = inscription(
            r"\text{properties} = f(A),\quad A = \text{atomic mass}",
            font_size=28,
        )
        self.play(FadeIn(ins), run_time=1.0, rate_func=EASE)

        # ── 金句定格：元素的性质是原子量的周期函数 ──
        quote = quote_card(
            "元素的性质是原子量的周期函数", "Mendeleev, 1869", size=26
        ).scale(0.85)
        quote.move_to([0.0, -2.07, 0.0])
        self.play(FadeIn(quote, shift=UP * 0.10), run_time=0.6, rate_func=EASE)
        self.wait(1.8)
        self.play(FadeOut(ins), FadeOut(quote), run_time=0.8, rate_func=EASE)

        # ── 6. 周期光波：自左向右扫过矩阵，同族元素同步亮起再回落 ──
        wave_x = ValueTracker(-5.30)
        band = VGroup(
            Rectangle(
                width=1.05,
                height=(ROW_Y[0] - ROW_Y[-1]) + CELL_H + 0.30,
                color=ACCENT,
                fill_opacity=0.07,
                stroke_width=0,
            ),
            Line(
                [0.0, -(ROW_Y[0] - ROW_Y[-1]) / 2 - CELL_H / 2 - 0.15, 0.0],
                [0.0, (ROW_Y[0] - ROW_Y[-1]) / 2 + CELL_H / 2 + 0.15, 0.0],
                stroke_width=2.2,
                color=ACCENT,
            ).set_opacity(0.38),
        )
        band.move_to([COL_X[0], TABLE_CY, 0.0])

        def move_band(m, *args, **kwargs):
            x = wave_x.get_value()
            m[0].move_to([x, TABLE_CY, 0.0])
            m[1].move_to([x, TABLE_CY, 0.0])

        band.add_updater(move_band)

        # 元素高亮：改用 vfx.scan_highlight——按「族列从左到右、列内自上而下」
        # 排序，lag_ratio 让依次点亮的时间与光波位置同步（替掉手写 updater）。
        ordered = sorted(
            groups.values(),
            key=lambda g: (
                round(float(g[0].get_center()[0]), 2),
                -float(g[0].get_center()[1]),
            ),
        )
        sweep = scan_highlight(ordered, lag_ratio=0.29, run_time=6.5)

        # 局部放大镜（画中画）：把 Ga 格放大，填掉左下空区
        # 半径压到 0.46、外圈下沿 -2.59、上沿 -1.53：完全落在表格下沿 (-1.50)
        # 与舞台下沿 (-2.65) 之间的空带里，不遮挡 Ga 格本身。
        lens = make_lens(
            groups["Ga"],
            center=np.array([-1.05, -2.06, 0.0]),
            radius=0.46,
            scale=3.4,
            color=BRASS,
            connect=True,
        )

        self.add(band)
        self.play(
            wave_x.animate(run_time=6.5, rate_func=linear).set_value(5.30),
            sweep,
            FadeIn(lens),
        )
        self.wait(0.8)

        clear_updaters_recursive(band)
        self.play(FadeOut(band), FadeOut(lens), run_time=0.8, rate_func=EASE)
        self.wait(0.4)

        # ── 7. 悬念：性质为何周期性重复？答案藏在"实心球"内部 ──
        hero = groups["C"]
        others = VGroup(*[g for k, g in groups.items() if k != "C"])
        self.play(FadeOut(others), FadeOut(cells), run_time=1.6, rate_func=EASE)
        self.wait(0.4)

        hero_r = atom_radius(12.011)
        big_scale = 1.05 / hero_r
        self.play(
            hero[0].animate.scale(big_scale).move_to(ORIGIN),
            FadeOut(hero[1]),
            run_time=2.6,
            rate_func=EASE,
        )

        # ── 实心原子：琥珀金印章（为 act4 的「劈开」埋伏笔）+ 脉冲波纹 ──
        solid_stamp = make_stamp("实心原子", "SOLID ATOM", color=STAMP_AMBER, font_size=28)
        solid_stamp.move_to([-3.90, 1.35, 0.0])
        self.play(
            stamp_slam(self, solid_stamp, run_time=0.46, shake=0.035, rings=False, sound="stamp"),
            pulse_rings(
                point=ORIGIN,
                color=STAMP_AMBER,
                n=3,
                r0=0.30,
                r1=1.60,
                run_time=0.80,
            ),
            scan_highlight([hero[0]], lag_ratio=0.0, run_time=0.80),
        )
        self.wait(0.3)

        hl = Circle(
            radius=1.05 * 0.20,
            color="#FFFFFF",
            fill_opacity=0.50,
            stroke_width=0,
        ).move_to(ORIGIN + np.array([-1.05 * 0.36, 1.05 * 0.38, 0.0]))
        self.play(FadeIn(hl), run_time=0.9, rate_func=EASE)
        self.play(
            Rotate(hl, angle=2 * PI, about_point=ORIGIN),
            run_time=3.2,
            rate_func=linear,
        )
        self.wait(1.6)
        self.play(FadeOut(solid_stamp), run_time=0.5, rate_func=EASE)

        print(
            "SAFE:",
            safe_report(plaque, bar, cells, groups["C"], hl),
        )
        close_to_black(
            self,
            FadeOut(VGroup(plaque, bar, hero[0], hl)),
            run_time=0.9,
        )


if __name__ == "__main__":
    PeriodicOrder().render()
