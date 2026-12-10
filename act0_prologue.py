# -*- coding: utf-8 -*-
"""
act0_prologue.py — Act 0 · 序幕：追问万物（2D · Scene）

《化学之美》分幕脚本 · Era I（古代哲思：暖炭墨 #0E0C0A / 炼金暗金 #D4AF37 /
朱砂铜红 #C85A32 / 象牙白 #E8DFC8）

全片主线：屏幕中央的"物质微粒"层层向内解剖。本幕只提出问题，不给出答案。

Soundtrack Cue — "Prologue · The Question of Matter"
------------------------------------------------------------------
器乐音色：  极简编制 —— 低音大提琴持续长音 + 稀疏钢片琴泛音 + 一层近乎
            听不见的电子低频噪声床；全程无鼓点、无和声旋律。
情绪弧线：  ① 空寂（0–4.9s）：几乎无声，只有噪声床与一次长混响；标尺出现
               时加入单音钢片琴，把"时间"拉长。
            ② 悬置（4.9–10.7s）：标尺收缩成右上角进度条，音色随之抽走，
               只留下大提琴的一个泛音——观众被留在"还有 2500 年没讲"的
               空位里。
            ③ 内省（10.7–23.8s）：微粒凝聚时大提琴渐厚；向内解剖时加入颗粒
               高频（雨落在金属箔上的沙沙声），每深入一层高频更细、更暗。
            ④ 收束（23.8–31.1s）：最内核浮现的一刻全部乐器让位，只留一颗
               微粒的高频泛音悬置，随后缓慢沉入黑场。
高潮卡点：  约 21.8s —— 第三层内核（最暗的一层圈层）浮现，底部铭文
            「What is matter made of?」同步落下：全片第一个"问题"落点。
真实时间轴（480p15 预览档实测，总时长 30.9s；时刻为抽帧核对后的近似值）：
  0.0 黑场淡入 + 左上标牌 / 0.8 时间标尺展开（底线→脊线→刻度→年份标签）
  / 4.9 静默凝视整条时间轴 / 7.1 中间七个年代隐去，只留 450 BCE 与 Present
  / 7.8 大标尺收缩迁移为右上角 EraTimelineBar / 10.7 一束微光凝聚成宏观
  物质微粒 / 15.7 镜头向微观深处推进（三级同心解剖，越深越暗）
  / 21.8 最内核浮现 + 底部铭文 / 26.0 微粒收缩为中央一颗发光微粒
  / 29.9 全部退场，缓入全黑
------------------------------------------------------------------
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import (
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    ORIGIN,
    ReplacementTransform,
    Scene,
    VGroup,
)

from common import (
    ACT_YEAR_LABELS,
    EASE,
    ERA_PALETTES,
    FORMULA_COLOR,
    apply_era,
    build_hud,
    close_to_black,
    en_text,
    inscription,
    make_glow_dot,
    make_soft_blob,
    make_stardust,
    mix_colors,
    open_from_black,
    q,
    safe_report,
)

ERA = "I"
PAL = ERA_PALETTES[ERA]
BG = PAL["bg"]
GOLD = PAL["accent"]
EMBER = PAL["aux"][0]
IVORY = PAL["aux"][1]

# ── 大标尺几何（舞台内 y = 0，跨度几乎占满安全区）────────────────────
RULER_X0 = -5.60
RULER_X1 = 5.60
RULER_Y = 0.00
RULER_LABEL_Y = 0.44


def build_ruler() -> VGroup:
    """极简时间标尺：底线 + 高亮脊线 + 里程碑刻度 + 极细年份标签。

    子结构与 common.EraTimelineBar 严格一致（base / progress / ticks / labels），
    以便最后用 ReplacementTransform 无缝收缩迁移为右上角的时间进度条。
    """
    xs = np.linspace(RULER_X0, RULER_X1, len(ACT_YEAR_LABELS))
    base = Line(
        [RULER_X0, RULER_Y, 0.0],
        [RULER_X1, RULER_Y, 0.0],
        stroke_width=1.4,
        color=GOLD,
    ).set_opacity(0.40)
    spine = Line(
        [RULER_X0, RULER_Y, 0.0],
        [RULER_X1, RULER_Y, 0.0],
        stroke_width=2.8,
        color=GOLD,
    ).set_opacity(0.92)
    ticks = VGroup(
        *[
            Dot(
                [x, RULER_Y, 0.0],
                radius=0.075,
                color=GOLD,
                fill_opacity=0.90,
                stroke_width=0,
            )
            for x in xs
        ]
    )
    labels = VGroup()
    for i, (x, text) in enumerate(zip(xs, ACT_YEAR_LABELS)):
        # 两端（450 BCE / Present）保持炼金暗金本色，中间年代压暗成余烬色
        color = GOLD if i in (0, len(xs) - 1) else mix_colors(BG, GOLD, 0.46)
        label = en_text(text, font_size=15, color=color)
        label.move_to([x, RULER_LABEL_Y, 0.0])
        labels.add(label)
    return VGroup(base, spine, ticks, labels)


def build_shell(radii, strengths, stroke_width: float = 1.7) -> VGroup:
    """同心结构圈层：越深越暗（越向微观内部，微光越难观测）。"""
    shell = VGroup()
    for radius, strength in zip(radii, strengths):
        shell.add(
            Circle(
                radius=float(radius),
                color=mix_colors(BG, GOLD, float(strength)),
                stroke_width=stroke_width,
                fill_opacity=0.0,
            )
        )
    return shell


def ghost_of(mob) -> VGroup:
    """mob 的全透明副本：用于"由透明渐显"的登场，保持 mob 自身的材质分布。"""
    return mob.copy().set_opacity(0.0)


class Prologue(Scene):
    """Act 0 · 序幕：追问万物（2D）。

    子画面：① 时间标尺展开 → ② 标尺收缩成右上角时间条 → ③ 微光凝聚成
    物质微粒 → ④ 三级向内解剖 → ⑤ 微粒收缩为中央一颗发光微粒。
    """

    def construct(self) -> None:
        apply_era(self, ERA)

        plaque, bar = build_hud(
            0,
            "c. 450 BCE · 追问万物",
            "Prologue · The Question of Matter",
            ERA,
        )
        stardust = make_stardust(
            n=q(70, 150),
            seed=7,
            color=GOLD,
            bg=BG,
            x_range=(-6.45, 6.45),
            y_range=(-2.52, 2.52),
            size_px=q(1.6, 2.4),
            strength=(0.04, 0.22),
        )
        self.add(stardust)

        ruler = build_ruler()
        ins = inscription(
            r"\text{What is matter made of?}",
            font_size=30,
            color=FORMULA_COLOR,
        )

        # ── 0.0s 黑场淡入 + 左上双语标牌 ──────────────────────────────
        open_from_black(self, FadeIn(plaque), run_time=0.8)

        # ── 0.8s 极简时间标尺展开：c. 450 BCE → Present ───────────────
        self.play(Create(ruler[0]), run_time=1.3, rate_func=EASE)  # → 2.1
        self.play(Create(ruler[1]), run_time=0.7, rate_func=EASE)  # → 2.8
        self.play(
            LaggedStart(
                *[FadeIn(tick, run_time=0.45) for tick in ruler[2]],
                lag_ratio=0.06,
            ),
            run_time=1.0,
            rate_func=EASE,
        )  # → 3.8
        self.play(
            LaggedStart(
                *[FadeIn(lab, run_time=0.60) for lab in ruler[3]],
                lag_ratio=0.05,
            ),
            run_time=1.1,
            rate_func=EASE,
        )  # → 4.9

        # ── 4.9s 静默凝视整条时间轴 ─────────────────────────────────
        self.wait(2.2)  # → 7.1

        # ── 7.1s 中间七个年代隐去，只留两端（450 BCE / Present）──────
        # 注意：必须逐个 FadeOut（每个标签都是场景中的顶层对象，FadeOut 会
        # 把它从场景移除）；若对 VGroup 一次性 FadeOut，Manim 会在收尾时把
        # 透明度还原，被淡出的标签会重新出现。
        self.play(
            *[FadeOut(lab, run_time=0.6) for lab in ruler[3][1:8]],
            run_time=0.7,
            rate_func=EASE,
        )  # → 7.8

        # ── 7.8s 大标尺收缩迁移为右上角 EraTimelineBar ───────────────
        self.play(
            ReplacementTransform(ruler, bar),
            run_time=1.5,
            rate_func=EASE,
        )  # → 9.3
        self.wait(1.4)  # → 10.7

        # ── 10.7s 一束微光在画布中央凝聚为宏观物质微粒 ───────────────
        blob_far = make_soft_blob(
            ORIGIN, radius=2.60, color=GOLD, peak_opacity=0.40, layers=16
        )
        blob_near = make_soft_blob(
            ORIGIN, radius=0.92, color=GOLD, peak_opacity=0.48, layers=16
        )
        self.play(
            ReplacementTransform(blob_far, blob_near),
            run_time=1.9,
            rate_func=EASE,
        )  # → 12.6

        core = make_glow_dot(ORIGIN, radius=0.115, color=IVORY, halos=3)
        self.play(
            ReplacementTransform(core.copy().scale(0.02), core),
            run_time=1.1,
            rate_func=EASE,
        )  # → 13.7
        self.wait(2.0)  # → 15.7

        # ── 15.7s 镜头向微观深处推进：逐层显现更小的结构圈层 ────────
        shell_a = build_shell(
            [2.05, 1.55, 1.12, 0.76, 0.48],
            [0.25, 0.40, 0.55, 0.72, 0.90],
        )
        self.play(
            ReplacementTransform(ghost_of(shell_a), shell_a),
            run_time=1.5,
            rate_func=EASE,
        )  # → 17.2
        self.wait(1.5)  # → 18.7

        shell_b = build_shell([0.48, 0.36, 0.27, 0.20], [0.22, 0.34, 0.48, 0.66])
        self.play(
            ReplacementTransform(shell_a, shell_a.copy().scale(2.45).set_opacity(0.0)),
            ReplacementTransform(ghost_of(shell_b), shell_b),
            run_time=1.7,
            rate_func=EASE,
        )  # → 20.4
        self.wait(1.4)  # → 21.8

        shell_c = build_shell([0.22, 0.17, 0.12], [0.26, 0.38, 0.52])
        self.play(
            ReplacementTransform(shell_b, shell_b.copy().scale(2.45).set_opacity(0.0)),
            ReplacementTransform(ghost_of(shell_c), shell_c),
            FadeIn(ins),
            run_time=1.8,
            rate_func=EASE,
        )  # → 23.8
        self.wait(2.2)  # → 26.0

        # ── 26.0s 微粒收缩为中央一颗克制的发光微粒 ──────────────────
        final_glow = make_glow_dot(ORIGIN, radius=0.085, color=IVORY, halos=3)
        self.play(
            ReplacementTransform(shell_c, shell_c.copy().scale(2.20).set_opacity(0.0)),
            ReplacementTransform(final_glow.copy().scale(0.02), final_glow),
            run_time=1.5,
            rate_func=EASE,
        )  # → 27.5
        self.wait(2.4)  # → 29.9

        print("SAFE(Prologue):", safe_report(plaque, bar, ins, final_glow, stardust))

        # ── 29.9s 收尾：全部退场 + 淡出到全黑 ────────────────────────
        close_to_black(
            self,
            FadeOut(final_glow),
            FadeOut(ins),
            FadeOut(bar),
            FadeOut(plaque),
            run_time=0.9,
        )  # → 30.8
