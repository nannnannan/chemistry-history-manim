# -*- coding: utf-8 -*-
"""
act10_finale.py — 终章：万物创造（2D · Scene · Era IV）

60.0s = 22 小节（cici_c.mp3 末段，88 BPM：拍 0.6818s / 小节 2.7273s）。
成片中按原速放入（fixed，不裁剪不提速），内部时间严格落在小节线上。

  A. 光速历史倒流（0 – 8.18s，小节 1–3）
     10 个里程碑剪影按倒序逐拍掠过镜头，年份同步倒流；最后一拍向中心汇聚
  B. 现代与未来爆发（8.18 – 32.73s，小节 4–12）
     sp³ 正四面体 → 共价网络生长 → DNA 双螺旋 → 分形之树 + 分子宇宙 → 尺度穿刺
  C. 题字（32.73 – 60.0s，小节 13–22）
     金色星尘中：「我们用了两千五百年读懂物质的语言」→「而现在，我们开始亲手书写它」
"""

from __future__ import annotations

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
    TAU,
    UP,
    Create,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    Polygon,
    ReplacementTransform,
    Rotate,
    Scene,
    config,
    VGroup,
    VMobject,
    linear,
    rate_functions,
)

from common import (
    ERA_PALETTES,
    TEXT_SUB,
    apply_era,
    build_hud,
    close_to_black,
    cue,
    en_text,
    make_glow_dot,
    make_soft_blob,
    make_stardust,
    open_from_black,
    zh_text,
)
from act0_prologue import (
    icon_balance,
    icon_benzene,
    icon_bohr,
    icon_cloud,
    icon_cosmos,
    icon_crt,
    icon_lattice,
    icon_pair,
    icon_periodic,
    icon_polyhedra,
    icon_scattering,
    icon_spectrum,
)
from vfx import camera_shake, flash, pulse_rings, quote_card, scan_on, zoom_through

ERA = "IV"
PAL = ERA_PALETTES[ERA]
BG = PAL["bg"]
GOLD = PAL["accent"]
EMBER = PAL["aux"][0]
CYAN = PAL["aux"][1]
IVORY = PAL["aux"][2]

FPS = int(round(config.frame_rate))
# 配乐真实拍长 0.6818s（88 BPM）不是整数帧；按帧率量化，保证每一段都是整数帧、整片逐帧卡点。
# 60fps：BEAT = 41 帧，BAR = 164 帧，22 小节 = 3608 帧 = 60.133s（见 v3_config.FINALE）。
BEAT = round(2.727273 / 4.0 * FPS) / FPS
BAR = 4.0 * BEAT

# ── 可调参数（改这里即可微调终章）─────────────────────────────────
QUOTE_1 = ("我们用了两千五百年读懂物质的语言", "For 2500 years, we learned to read the language of matter")
QUOTE_2 = "而现在，我们开始亲手书写它"
TREE_DEPTH = 6  # 分形之树递归深度
TREE_LENGTH = 1.25  # 分形之树主干长度
GALAXY_N = 34  # 分子宇宙的图标数量

# 倒流的十个里程碑：(年代, 颜色, 图形)
REWIND = [
    ("PRESENT", GOLD, icon_cosmos),
    ("1931", "#FFD166", icon_benzene),
    ("1927", "#7C6CFF", icon_pair),
    ("1926", "#FF4D8D", icon_cloud),
    ("1913", CYAN, icon_bohr),
    ("1911", "#C7D6E8", icon_scattering),
    ("1897", "#5BC0BE", icon_crt),
    ("1869", "#4FA3D1", icon_periodic),
    ("1661", "#E5A93C", icon_balance),
    ("400 BCE", "#D4AF37", icon_polyhedra),
]


def _tetra(c: str) -> VGroup:
    """sp³ 正四面体（线框投影）。"""
    pts = [1.55 * np.array([np.cos(a), np.sin(a), 0.0]) for a in (PI / 2, 7 * PI / 6, 11 * PI / 6)]
    inner = np.array([0.18, -0.12, 0.0])
    return VGroup(
        Polygon(*pts, color=c, stroke_width=3.0),
        *[Line(inner, p, color=c, stroke_width=1.8) for p in pts],
        *[make_glow_dot(p, radius=0.06, color=c) for p in pts],
        make_glow_dot(inner, radius=0.05, color=c),
    )


def _bonds(tetra: VGroup):
    """从四面体四个顶点向外伸出四根 C–H 键。"""
    c = tetra.get_center()
    bonds, hydrogens = [], []
    for v in (PI / 2, 7 * PI / 6, 11 * PI / 6):
        d = np.array([np.cos(v), np.sin(v), 0.0])
        end = c + d * 2.55
        bonds.append(Line(c + d * 1.55, end, color=CYAN, stroke_width=2.0))
        hydrogens.append(make_glow_dot(end, radius=0.085, color=IVORY, halos=3))
    return bonds, hydrogens


def _network(center, rings: int = 4):
    """蜂窝状共价网络：返回按到中心距离排序的 (原子, 键)。"""
    a = 0.62
    pts = []
    for q in range(-rings, rings + 1):
        for r in range(-rings, rings + 1):
            p = np.array([a * (q + r * 0.5), a * r * np.sqrt(3) / 2.0, 0.0])
            if np.linalg.norm(p) <= rings * a * 0.95 + 1e-6:
                pts.append(p)
    pts.sort(key=lambda p: float(np.linalg.norm(p)))
    center = np.array(center, dtype=float)
    atoms = [
        make_glow_dot(center + p, radius=0.05, color=GOLD if i % 3 else CYAN, halos=2)
        for i, p in enumerate(pts)
    ]
    bonds = []
    for i, p in enumerate(pts):
        for j in range(i + 1, len(pts)):
            if abs(float(np.linalg.norm(p - pts[j])) - a) < 1e-3:
                bond = Line(center + p, center + pts[j], color=GOLD, stroke_width=1.6)
                bond.set_stroke(opacity=0.85)
                bonds.append(bond)
    bonds.sort(key=lambda b: float(np.linalg.norm(b.get_center() - center)))
    return atoms, bonds


def _dna(x0: float = -5.2, x1: float = 5.2, amp: float = 0.85, turns: float = 3.0, n: int = 160, y0: float = 0.0):
    """DNA 双螺旋：两条正弦链 + 碱基对横档 + 节点。"""
    xs = np.linspace(x0, x1, n)
    ph = 2 * PI * turns * (xs - x0) / (x1 - x0)
    a = np.column_stack([xs, y0 + amp * np.sin(ph), np.zeros(n)])
    b = np.column_stack([xs, y0 - amp * np.sin(ph), np.zeros(n)])
    sa = VMobject(color=GOLD, stroke_width=3.2).set_points_smoothly(a)
    sb = VMobject(color=CYAN, stroke_width=3.2).set_points_smoothly(b)
    rungs = VGroup()
    for k in range(2, n - 2, 7):
        rung = Line(a[k], b[k], color=IVORY, stroke_width=1.4)
        rung.set_stroke(opacity=0.55)
        rungs.add(rung)
    nodes = VGroup(
        *[make_glow_dot(a[k], radius=0.04, color=GOLD, halos=2) for k in range(0, n, 8)],
        *[make_glow_dot(b[k], radius=0.04, color=CYAN, halos=2) for k in range(0, n, 8)],
    )
    return VGroup(sa, sb, rungs, nodes)


def _fractal_tree(origin, length, angle, depth, rng, branches, tips):
    """分形之树：递归分叉，末梢记入 tips。"""
    end = origin + length * np.array([np.cos(angle), np.sin(angle), 0.0])
    branches.append(Line(origin, end, stroke_width=1.0 + 0.55 * depth, color=GOLD))
    if depth <= 1:
        tips.append(end)
        return
    for k in range(2):
        spread = rng.uniform(0.28, 0.62) * (1 if k == 0 else -1)
        _fractal_tree(
            end,
            length * rng.uniform(0.66, 0.80),
            angle + spread + rng.uniform(-0.08, 0.08),
            depth - 1,
            rng,
            branches,
            tips,
        )


def _galaxy(rng, n: int = 34) -> Group:
    """分子宇宙：旋臂状散布的小分子图标。"""
    g = Group()
    makers = [icon_benzene, icon_polyhedra, icon_pair, icon_spectrum, icon_lattice]
    cols = [GOLD, CYAN, EMBER, IVORY]
    for k in range(n):
        r = rng.uniform(2.7, 6.1)
        a = rng.uniform(0, TAU)
        p = np.array([r * np.cos(a), 0.42 * r * np.sin(a), 0.0])
        g.add(makers[k % len(makers)](cols[k % len(cols)]).scale(rng.uniform(0.10, 0.20)).move_to(p))
    return g


class Finale(Scene):
    """终章（2D）：历史倒流 → 万物创造 → 题字。"""

    def construct(self) -> None:
        apply_era(self, ERA)
        dust = make_stardust(
            n=180, seed=21, color=GOLD, bg=BG, strength=(0.08, 0.42), size_px=2.2
        )
        self.add(dust)
        core = make_glow_dot(ORIGIN, radius=0.07, color=GOLD, halos=3)
        open_from_black(self, FadeIn(core, scale=0.3), run_time=BEAT)

        # ═══ A. 光速历史倒流（小节 1–3）═══
        year = en_text("PRESENT", font_size=40, color=GOLD).move_to([0.0, -2.2, 0.0])
        self.add(year)
        for i, (yr, color, fn) in enumerate(REWIND):
            icon = fn(color).scale(0.25).move_to(ORIGIN)
            new_year = en_text(yr, font_size=40, color=color).move_to([0.0, -2.2, 0.0])
            cue(self, "whoosh", dur=0.5)
            cue(self, "blip", pitch=1.0 + 0.04 * i)
            self.add(icon)
            # 年份在 0.16s 内快速翻牌（不要整拍渐变，否则数字会一直处在半变形状态）
            self.play(
                icon.animate(
                    rate_func=rate_functions.ease_in_quad, run_time=BEAT
                ).scale(10.0).set_opacity(0.0),
                ReplacementTransform(year, new_year, run_time=0.16),
            )
            year = new_year
            self.remove(icon)
        # 最后一拍：向中心汇聚
        cue(self, "riser", dur=BEAT)
        self.play(
            core.animate(rate_func=rate_functions.ease_in_cubic).scale(9.0),
            FadeOut(year),
            run_time=BEAT,
        )

        # ═══ B. 现代与未来爆发（小节 4–12）═══
        plaque, bar = build_hud(15, "PRESENT · 万物创造", "The Molecular Universe", ERA)
        tetra = _tetra(GOLD).move_to(ORIGIN + UP * 0.1)
        cue(self, "boom")
        self.remove(core)
        self.play(
            FadeIn(tetra, scale=0.25, run_time=0.9),
            pulse_rings(ORIGIN + UP * 0.1, color=GOLD, n=3, r0=0.4, r1=5.0, stroke=4.0, run_time=1.2),
            flash(self, color="#FFF3D0", peak=0.7, run_time=0.5),
            camera_shake(self, amp=0.05, run_time=0.4, seed=5),
            FadeIn(plaque, shift=DOWN * 0.1, run_time=0.8),
            FadeIn(bar, run_time=0.8),
        )
        bonds, hydrogens = _bonds(tetra)
        cue(self, "chime")
        self.play(
            LaggedStart(*[Create(b) for b in bonds], lag_ratio=0.25),
            LaggedStart(*[FadeIn(h, scale=0.4) for h in hydrogens], lag_ratio=0.25),
            run_time=0.9,
        )
        self.wait(BAR - 1.2 - 0.9)

        # 小节 5–6：共价网络生长
        atoms, net_bonds = _network(ORIGIN + UP * 0.1, rings=4)
        net = Group(tetra, *hydrogens, *net_bonds, *atoms)
        self.play(
            tetra.animate.scale(0.30).set_opacity(0.65),
            *[h.animate.set_opacity(0.0) for h in hydrogens],
            *[b.animate.set_opacity(0.0) for b in bonds],
            scan_on(net_bonds, lag_ratio=0.05, run_time=3.0, scene=self, sound=None),
            run_time=3.0,
        )
        self.remove(*hydrogens, *bonds)
        cue(self, "roll", dur=1.2)
        self.play(scan_on(atoms, lag_ratio=0.03, run_time=1.2, scene=self, sound=None))
        self.play(net.animate.scale(1.06), run_time=BAR * 2 - 3.0 - 1.2)

        # 小节 7–8：DNA 双螺旋
        dna = _dna(y0=0.15)
        cue(self, "whoosh", dur=0.7)
        self.play(
            net.animate.scale(0.5).set_opacity(0.0),
            Create(dna[0], run_time=2.2),
            Create(dna[1], run_time=2.2),
        )
        self.remove(net)
        cue(self, "tick", n=14)
        self.play(scan_on(dna[2], lag_ratio=0.08, run_time=1.6, scene=self, sound=None))
        self.play(dna.animate.scale(1.05), run_time=BAR * 2 - 2.2 - 1.6)

        # 小节 9–10：分形之树 + 分子宇宙
        rng = np.random.default_rng(2026)
        branches, tips = [], []
        _fractal_tree(np.array([0.0, -2.35, 0.0]), TREE_LENGTH, PI / 2, TREE_DEPTH, rng, branches, tips)
        tip_dots = [make_glow_dot(p, radius=0.05, color=GOLD, halos=2) for p in tips]
        galaxy = _galaxy(rng, GALAXY_N)
        cue(self, "whoosh", dur=0.7)
        self.play(
            dna.animate.scale(0.12).move_to([0.0, -2.35, 0.0]).set_opacity(0.0),
            LaggedStart(*[Create(b) for b in branches], lag_ratio=0.02, run_time=3.2),
        )
        cue(self, "shimmer")
        self.play(
            FadeIn(galaxy, scale=0.6),
            LaggedStart(*[FadeIn(t, scale=0.3) for t in tip_dots], lag_ratio=0.05),
            run_time=1.8,
        )
        world = Group(dna, *branches, *tip_dots, galaxy)
        self.add(world)
        self.play(world.animate.scale(1.05), run_time=BAR * 2 - 3.2 - 1.8)

        # 小节 11–12：旋转蓄力 → 尺度穿刺
        cue(self, "riser", dur=2 * BAR - 2 * BEAT)
        self.play(
            Rotate(
                world,
                angle=0.55,
                about_point=ORIGIN,
                rate_func=linear,
                run_time=2 * BAR - 2 * BEAT,
            )
        )
        gold_dust = make_stardust(
            n=260,
            seed=33,
            color=GOLD,
            bg=BG,
            x_range=(-6.6, 6.6),
            y_range=(-2.6, 2.9),
            size_px=2.8,
            strength=(0.15, 0.80),
        )
        halo = make_soft_blob(ORIGIN, radius=3.2, color=GOLD, peak_opacity=0.16, layers=14)
        self.add(gold_dust, halo)
        self.play(
            *zoom_through(
                self,
                center=ORIGIN,
                factor=9.0,
                run_time=2 * BEAT,
                color="#FFF3D0",
                peak=0.9,
                exclude=(plaque, bar, dust, gold_dust, halo),
            ),
            run_time=2 * BEAT,
        )
        self.remove(world)

        # ═══ C. 题字（小节 13–22）═══
        cue(self, "sub", gain=0.6)
        gold_dust.add_updater(lambda m, dt: m.shift(RIGHT * 0.035 * dt + DOWN * 0.012 * dt))
        self.wait(BAR)

        q1 = quote_card(QUOTE_1[0], QUOTE_1[1], size=42).move_to(UP * 0.55)
        cue(self, "shimmer")
        self.play(FadeIn(q1, shift=UP * 0.15), run_time=1.2)
        self.play(q1.animate.scale(1.03), run_time=BAR * 2 - 1.2)

        q2 = zh_text(QUOTE_2, font_size=50, color=GOLD).move_to(DOWN * 0.95)
        rule2 = Line(LEFT * 2.2, RIGHT * 2.2, stroke_width=1.4, color=GOLD)
        rule2.set_opacity(0.8).move_to(DOWN * 0.35)
        cue(self, "chime")
        cue(self, "shimmer")
        self.play(
            q1.animate.set_opacity(0.5).shift(UP * 0.25),
            Create(rule2),
            FadeIn(q2, shift=UP * 0.2),
            run_time=1.2,
        )
        self.play(VGroup(q1, rule2, q2).animate.scale(1.03), run_time=BAR * 3 - 1.2)

        end_mark = zh_text("化学之美 · 完", font_size=20, color=TEXT_SUB).move_to(DOWN * 2.1)
        cue(self, "ping")
        self.play(FadeIn(end_mark), run_time=1.0)
        self.wait(BAR * 3 - 1.0)

        gold_dust.clear_updaters()
        close_to_black(
            self,
            FadeOut(q1),
            FadeOut(q2),
            FadeOut(rule2),
            FadeOut(end_mark),
            FadeOut(halo),
            FadeOut(plaque),
            FadeOut(bar),
            run_time=BAR,
        )
