# -*- coding: utf-8 -*-
"""
act0_prologue.py — 冷开场：两千五百年快闪（2D · Scene）

V3 开场钩子（13.6s，按 cici_cut.mp3 的节拍网格编排：拍 0.8s / 半拍 0.4s / 小节 3.2s）
  0.0 – 0.8   黑场中一粒微光
  0.8 – 6.4   14 张 0.4s 快闪：标志性图形 + 年代大字，时代色温随年代推进
  6.4 – 7.2   所有图形向中心坍缩
  7.2（强拍） 片名《化学之美》砸下 + 冲击波 + 闪白 + 抖动
  8.0         副题「两千五百年，人类如何看见不可见之物」
  10.4（强拍）片名收束为一粒微光 → 「c. 450 BCE · 追问万物」+ 铭文 What is matter made of?
  13.2 – 13.6 光爆转场进入 Act 1

本片段在成片中按原速放入（fixed，不裁剪不提速），所以内部时间必须严格等于配乐拍点。
旧的「时间标尺 + 三级解剖」序幕见 git 历史（14bfe33），本文件已整体重写。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import (
    BOLD,
    DEGREES,
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    TAU,
    UP,
    Arc,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Group,
    Line,
    Polygon,
    RegularPolygon,
    Restore,
    RoundedRectangle,
    Scene,
    Square,
    Text,
    VGroup,
    VMobject,
    linear,
    rate_functions,
)

import physics
from common import (
    EASE,
    ERA_PALETTES,
    FORMULA_COLOR,
    TEXT_SUB,
    apply_era,
    breathe,
    build_hud,
    close_to_black,
    cue,
    en_text,
    fit_cloud,
    inscription,
    make_glow_cloud,
    make_glow_dot,
    make_soft_blob,
    make_stardust,
    open_from_black,
    zh_text,
)
from vfx import camera_shake, collapse, flash, pulse_rings

ERA = "I"
PAL = ERA_PALETTES[ERA]
BG = PAL["bg"]
GOLD = PAL["accent"]
IVORY = PAL["aux"][1]

BEAT = 0.8  # cici_cut.mp3 的拍长（75 BPM）
HALF = BEAT / 2  # 快闪间隔：半拍 0.4s
STAGE = UP * 0.55  # 图形中心
YEAR_Y = -2.05  # 年代大字中心

# ── 可调参数（改这里即可微调开场）─────────────────────────────────
ICON_SCALE = 1.3  # 快闪图形相对原始尺寸的放大倍数
YEAR_SIZE = 72  # 年代大字字号
TITLE_SIZE = 150  # 片名《化学之美》字号
SUB_SIZE = 30  # 副题字号


def _check_grid() -> None:
    """成片把本片段固定放在 0–13.6s；若配乐拍长变了，打印提醒。"""
    grid = Path(__file__).resolve().parent / "output" / "audio" / "cici_cut_grid.json"
    if grid.exists():
        period = float(json.loads(grid.read_text(encoding="utf-8"))["beat_period"])
        if abs(period - BEAT) > 0.01:
            print(f"[Prologue] 警告：配乐拍长 {period:.4f}s ≠ 本场景假设的 {BEAT}s，卡点会漂移")


# ───────────────────────────── 快闪图形 ─────────────────────────────
def icon_polyhedra(c: str) -> VGroup:
    """正四面体（线框）。"""
    pts = [
        1.55 * np.array([np.cos(a), np.sin(a), 0.0]) for a in (PI / 2, 7 * PI / 6, 11 * PI / 6)
    ]
    inner = np.array([0.18, -0.12, 0.0])
    return VGroup(
        Polygon(*pts, color=c, stroke_width=2.8),
        *[Line(inner, p, color=c, stroke_width=1.6) for p in pts],
        *[make_glow_dot(p, radius=0.055, color=c) for p in pts],
        make_glow_dot(inner, radius=0.045, color=c),
    )


def icon_balance(c: str) -> VGroup:
    """天平（质量守恒的象征）。"""
    post = Line(DOWN * 1.3, UP * 1.1, color=c, stroke_width=2.6)
    base = Line(LEFT * 0.7 + DOWN * 1.3, RIGHT * 0.7 + DOWN * 1.3, color=c, stroke_width=2.6)
    tilt = 11 * DEGREES
    pivot = UP * 1.1
    a = 1.9 * np.array([np.cos(tilt), np.sin(tilt), 0.0])
    b = 1.9 * np.array([-np.cos(tilt), np.sin(tilt), 0.0])
    beam = Line(pivot + a, pivot + b, color=c, stroke_width=2.6)
    pans = VGroup()
    for end in (pivot + a, pivot + b):
        hook = Line(end, end + DOWN * 0.75, color=c, stroke_width=1.4)
        pan = Arc(radius=0.55, start_angle=PI, angle=PI, color=c, stroke_width=2.2)
        pan.move_arc_center_to(end + DOWN * 0.75)
        weight = make_glow_dot(end + DOWN * 0.98, radius=0.09, color=c)
        pans.add(VGroup(hook, pan, weight))
    return VGroup(post, base, beam, pans, make_glow_dot(pivot, radius=0.06, color=c))


def icon_solid_atom(c: str) -> VGroup:
    """道尔顿的实心小球。"""
    blob = make_soft_blob(ORIGIN, radius=1.45, color=c, peak_opacity=0.5, layers=14)
    ring = Circle(radius=1.45, color=c, stroke_width=2.4)
    hi = make_glow_dot(LEFT * 0.5 + UP * 0.55, radius=0.09, color="#FFFFFF")
    return VGroup(blob, ring, hi)


def icon_periodic(c: str) -> VGroup:
    """周期表矩阵。"""
    cells = VGroup()
    rng = np.random.default_rng(3)
    for r in range(4):
        for col in range(8):
            sq = Square(side_length=0.34, color=c, stroke_width=1.4)
            sq.move_to([(col - 3.5) * 0.46, (1.5 - r) * 0.46, 0.0])
            if (r + col) % 5 == 0 or rng.uniform() < 0.18:
                sq.set_fill(c, opacity=0.85)
            cells.add(sq)
    return cells


def icon_crt(c: str) -> VGroup:
    """阴极射线管：电子束 + 偏转板 + 荧光屏。"""
    tube = RoundedRectangle(width=4.6, height=1.9, corner_radius=0.9, color=c, stroke_width=1.4)
    tube.set_stroke(opacity=0.5)
    beam = Line(LEFT * 2.0, RIGHT * 1.45, color=c, stroke_width=3.0)
    plates = VGroup(
        Line(LEFT * 0.6 + UP * 0.45, RIGHT * 0.5 + UP * 0.45, color=c, stroke_width=2.4),
        Line(LEFT * 0.6 + DOWN * 0.45, RIGHT * 0.5 + DOWN * 0.45, color=c, stroke_width=2.4),
    )
    screen = Arc(radius=1.7, start_angle=-0.6, angle=1.2, color=c, stroke_width=2.8)
    screen.move_arc_center_to(LEFT * 0.1)
    hit = make_glow_dot(RIGHT * 1.5, radius=0.11, color="#7CFFB2")
    return VGroup(tube, beam, plates, screen, hit)


def icon_scattering(c: str) -> VGroup:
    """α 粒子散射：多数直穿，少数大角度反弹。"""
    nuc = make_glow_dot(RIGHT * 0.6, radius=0.13, color="#FFB627")
    lines = VGroup()
    for y, kind in ((1.1, 0), (0.55, 0), (0.18, 1), (-0.25, 2), (-0.7, 0), (-1.15, 0)):
        start = np.array([-2.1, y, 0.0])
        if kind == 0:
            corners = [start, np.array([2.1, y, 0.0])]
            col, w = c, 1.8
        elif kind == 1:
            corners = [start, np.array([0.2, y, 0.0]), np.array([2.1, y + 0.45, 0.0])]
            col, w = c, 2.0
        else:
            corners = [start, np.array([0.25, y, 0.0]), np.array([-1.7, y - 0.9, 0.0])]
            col, w = "#FF4B3A", 2.6
        lines.add(VMobject(color=col, stroke_width=w).set_points_as_corners(corners))
    return VGroup(lines, nuc)


def icon_bohr(c: str) -> VGroup:
    """玻尔量子化轨道。"""
    g = VGroup()
    for r in (0.55, 1.0, 1.45):
        g.add(Circle(radius=r, color=c, stroke_width=1.6).set_stroke(opacity=0.8))
    g.add(make_glow_dot(ORIGIN, radius=0.1, color="#FFB627"))
    for r, a in ((0.55, 0.6), (1.0, 2.4), (1.45, 4.2)):
        g.add(make_glow_dot(r * np.array([np.cos(a), np.sin(a), 0.0]), radius=0.06, color=c))
    return g


def icon_spectrum(_c: str) -> VGroup:
    """氢原子可见光谱的四条谱线（Hα 656 / Hβ 486 / Hγ 434 / Hδ 410 nm）。"""
    g = VGroup()
    for x, col in ((-1.2, "#FF4D5E"), (-0.4, "#38E8FF"), (0.4, "#5B7CFF"), (1.2, "#9B5BFF")):
        g.add(make_soft_blob(np.array([x, 0.0, 0.0]), radius=0.55, color=col, peak_opacity=0.45, layers=10))
        g.add(Line(np.array([x, -1.3, 0.0]), np.array([x, 1.3, 0.0]), color=col, stroke_width=4.0))
    return g


def icon_cloud(_c: str) -> Group:
    """2p_z 概率云（真实采样：physics.sample_orbital）。"""
    n = 520
    xyz, psi, dens = physics.sample_orbital(2, 1, 0, n, seed=11)
    pts = fit_cloud(xyz, radius=1.5, percentile=97.0, n_keep=n)
    colors = ["#38E8FF" if v >= 0 else "#FF4D8D" for v in psi]
    bright = np.clip((dens / dens.max()) ** 0.3, 0.35, 1.0)
    return make_glow_cloud(
        np.column_stack([pts[:, 0], pts[:, 2], np.zeros(n)]),
        colors=colors,
        brightness=bright,
        bg="#04060D",
    )


def icon_pair(_c: str) -> VGroup:
    """共用电子对：两个交叠的电子云。"""
    a = make_soft_blob(LEFT * 0.62, radius=1.15, color="#38E8FF", peak_opacity=0.5, layers=12)
    b = make_soft_blob(RIGHT * 0.62, radius=1.15, color="#FF4D8D", peak_opacity=0.5, layers=12)
    mid = make_glow_dot(ORIGIN, radius=0.1, color="#FFFFFF")
    return VGroup(a, b, mid)


def icon_benzene(c: str) -> VGroup:
    """苯环：六元环 + 离域 π 电子环。"""
    glow = make_soft_blob(ORIGIN, radius=2.0, color=c, peak_opacity=0.22, layers=12)
    hexa = RegularPolygon(n=6, color=c, stroke_width=3.0).scale(1.45)
    ring = Circle(radius=0.95, color=c, stroke_width=2.0)
    verts = hexa.get_vertices()
    doubles = VGroup(
        *[Line(verts[i] * 0.80, verts[(i + 1) % 6] * 0.80, color=c, stroke_width=2.0) for i in (0, 2, 4)]
    )
    return VGroup(glow, hexa, ring, doubles)


def icon_lattice(c: str) -> VGroup:
    """金刚石型共价网络。"""
    g = VGroup()
    pts = []
    for r in range(3):
        for col in range(4):
            x = (col - 1.5) * 1.0 + (0.5 if r % 2 else 0.0) - 0.25
            pts.append(np.array([x, (1 - r) * 0.85, 0.0]))
    for i, p in enumerate(pts):
        for j in range(i + 1, len(pts)):
            if np.linalg.norm(p - pts[j]) < 1.15:
                g.add(Line(p, pts[j], color=c, stroke_width=1.5).set_stroke(opacity=0.75))
    for p in pts:
        g.add(make_glow_dot(p, radius=0.06, color=c))
    return g


def icon_cosmos(_c: str) -> VGroup:
    """分子宇宙：旋臂状发光点群。"""
    rng = np.random.default_rng(9)
    g = VGroup()
    for _ in range(150):
        r = rng.uniform(0.1, 1.9)
        a = rng.uniform(0, TAU) + 2.4 * r
        p = np.array([r * np.cos(a), 0.62 * r * np.sin(a), 0.0])
        col = "#FFD166" if rng.uniform() < 0.7 else "#7CE7FF"
        g.add(make_glow_dot(p, radius=rng.uniform(0.018, 0.05), color=col, halos=2))
    return g


# (年代, 时代, 颜色, 图形)
FLASHES = [
    ("450 BCE", "I", "#D4AF37", icon_polyhedra),
    ("400 BCE", "I", "#D4AF37", icon_balance),
    ("1661", "II", "#E5A93C", icon_balance),
    ("1803", "II", "#C7D6E8", icon_solid_atom),
    ("1869", "II", "#4FA3D1", icon_periodic),
    ("1897", "II", "#5BC0BE", icon_crt),
    ("1911", "II", "#C7D6E8", icon_scattering),
    ("1913", "III", "#38E8FF", icon_bohr),
    ("1913", "III", "#38E8FF", icon_spectrum),
    ("1926", "III", "#FF4D8D", icon_cloud),
    ("1927", "III", "#7C6CFF", icon_pair),
    ("1931", "III", "#FFD166", icon_benzene),
    ("1931", "III", "#FFD166", icon_lattice),
    ("PRESENT", "IV", "#FFD166", icon_cosmos),
]


class Prologue(Scene):
    """冷开场（2D）：快闪 → 坍缩 → 片名 → 追问万物。"""

    def construct(self) -> None:
        _check_grid()
        apply_era(self, ERA)
        stardust = make_stardust(
            n=120,
            seed=7,
            color=GOLD,
            bg=BG,
            x_range=(-6.5, 6.5),
            y_range=(-2.6, 2.9),
            size_px=2.0,
            strength=(0.05, 0.25),
        )
        self.add(stardust)

        # ── 0.0–0.8 黑场中一粒微光 ─────────────────────────────────────
        seed_dot = make_glow_dot(ORIGIN, radius=0.05, color=IVORY, halos=3)
        cue(self, "riser", dur=BEAT)
        open_from_black(self, FadeIn(seed_dot, scale=0.2), run_time=BEAT)

        # ── 0.8–6.4 十四张快闪 ─────────────────────────────────────────
        xs = np.linspace(-2.6, 2.6, len(FLASHES))
        ticks = VGroup(
            *[Dot([x, -2.95, 0.0], radius=0.028, color=TEXT_SUB).set_opacity(0.35) for x in xs]
        )
        self.add(ticks)
        prev = []
        for i, (year, era, color, fn) in enumerate(FLASHES):
            self.camera.background_color = ERA_PALETTES[era]["bg"]
            icon = fn(color).scale(ICON_SCALE).move_to(STAGE)
            label = en_text(year, font_size=YEAR_SIZE, color=color).move_to([0.0, YEAR_Y, 0.0])
            cue(self, "blip", pitch=1.0 + 0.05 * i)
            ticks[i].set_color(color).set_opacity(1.0)
            self.remove(*prev)
            self.play(
                FadeIn(icon, scale=1.32),
                FadeIn(label, shift=DOWN * 0.22),
                run_time=HALF,
                rate_func=rate_functions.ease_out_cubic,
            )
            prev = [icon, label]

        # ── 6.4–7.2 向心坍缩 ───────────────────────────────────────────
        self.remove(*prev)
        ring = []
        for i, (_year, _era, color, fn) in enumerate(FLASHES):
            a = TAU * i / len(FLASHES) + PI / 2
            pos = 3.3 * np.array([np.cos(a), np.sin(a), 0.0]) + UP * 0.2
            ring.append(fn(color).scale(0.26).move_to(pos))
        gather = make_soft_blob(UP * 0.35, radius=0.5, color=GOLD, peak_opacity=0.6, layers=12)
        years = en_text("2500 YEARS", font_size=YEAR_SIZE, color=IVORY).move_to([0.0, YEAR_Y, 0.0])
        cue(self, "riser", dur=BEAT)
        self.play(
            collapse(ring, center=UP * 0.35, run_time=BEAT, scene=self, sound=None),
            FadeIn(years, shift=DOWN * 0.2, run_time=0.3),
            gather.animate.scale(7.0, about_point=UP * 0.35),
            run_time=BEAT,
        )
        self.remove(*ring)

        # ── 7.2 强拍：片名砸下 ─────────────────────────────────────────
        self.camera.background_color = BG
        glow = make_soft_blob(UP * 0.45, radius=4.4, color=GOLD, peak_opacity=0.30, layers=14)
        self.add(glow)
        title = Text("《化学之美》", font="Noto Serif SC", weight=BOLD, font_size=TITLE_SIZE, color=IVORY)
        title.move_to(UP * 0.55)
        cue(self, "boom")
        title.save_state()
        title.scale(2.6).set_opacity(0.0)
        self.play(
            Restore(title, rate_func=rate_functions.ease_out_back, run_time=0.55),
            pulse_rings(UP * 0.45, color=GOLD, n=3, r0=0.8, r1=6.2, stroke=4.5, run_time=0.8),
            camera_shake(self, amp=0.07, run_time=0.45, seed=3),
            flash(self, color="#FFF3D0", peak=0.75, run_time=0.45),
            FadeOut(years, run_time=0.25),
        )

        # ── 8.0 副题 ───────────────────────────────────────────────────
        rule = Line(LEFT * 1.6, RIGHT * 1.6, stroke_width=1.4, color=GOLD).set_opacity(0.8)
        rule.move_to(DOWN * 0.45)
        sub = zh_text("两千五百年，人类如何看见不可见之物", font_size=SUB_SIZE, color=IVORY)
        sub.set_opacity(0.92).move_to(DOWN * 0.98)
        cue(self, "shimmer")
        self.play(Create(rule, run_time=0.5), FadeIn(sub, shift=UP * 0.15, run_time=0.6))
        self.play(
            VGroup(title, rule, sub).animate.scale(1.045), run_time=1.8, rate_func=linear
        )

        # ── 10.4 强拍：收束为一粒微光 → 追问万物 ───────────────────────
        plaque, bar = build_hud(
            0,
            "c. 450 BCE · 追问万物",
            "Prologue · The Question of Matter",
            ERA,
        )
        ins = inscription(r"\text{What is matter made of?}", font_size=30, color=FORMULA_COLOR)
        blob = make_soft_blob(ORIGIN, radius=1.7, color=GOLD, peak_opacity=0.42, layers=16)
        core = make_glow_dot(ORIGIN, radius=0.115, color=IVORY, halos=3)
        cue(self, "whoosh")
        self.play(
            collapse([title, rule, sub, glow], center=ORIGIN, run_time=0.6, scene=self, sound=None),
            FadeIn(plaque, shift=DOWN * 0.1, run_time=0.6),
            FadeIn(bar, run_time=0.6),
            FadeOut(ticks, run_time=0.3),
        )
        self.remove(title, rule, sub, glow)
        cue(self, "chime")
        self.play(
            FadeIn(blob, scale=0.15),
            FadeIn(core, scale=0.15),
            FadeIn(ins, shift=UP * 0.1),
            run_time=0.8,
            rate_func=EASE,
        )
        self.play(breathe(core, scale=1.14, run_time=1.4))

        # ── 13.2–13.6 光爆转场进入 Act 1 ───────────────────────────────
        close_to_black(
            self,
            FadeOut(core),
            FadeOut(blob),
            FadeOut(ins),
            FadeOut(plaque),
            FadeOut(bar),
            run_time=0.4,
        )
