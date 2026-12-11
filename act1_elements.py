# -*- coding: utf-8 -*-
"""
act1_elements.py — Act 1 · 远古哲思：四元素与不可分之微粒（3D · ThreeDScene）

《化学之美》分幕脚本 · Era I（古代哲思：暖炭墨 #0E0C0A / 炼金暗金 #D4AF37 /
朱砂铜红 #C85A32 / 象牙白 #E8DFC8）

柏拉图《蒂玛欧斯篇》的四元素 —— 火（正四面体）、土（正六面体）、气（正八面体）、
水（正二十面体）—— 与德谟克利特不可再分的 Atomos 在同一画面里对峙：
几何猜想 vs. 不可分的实在。本幕为 Act 8 的 sp3 正四面体构型埋下第一颗种子。

Soundtrack Cue — "Classical Elements & Atomos"
------------------------------------------------------------------
器乐音色：  拨弦古琴 + 玻璃钟琴 + 低音弦乐（contrabass）+ 极轻的金属摩擦噪声；
            另有一段极慢的圆号长音，只在 Atomos 出现时才浮现。
情绪弧线：  ① 庄严（0–12.4s）：四元素依次点亮，古琴单音逐个落下，像博物馆
               依次点亮四盏展柜灯；镜头保持静止，让几何自己说话。
            ② 拆解（13.2–18.7s）：面片沿法向外移，金属摩擦噪声进入；重构时
               玻璃钟琴给出两声清脆落点（拆 / 合）。
            ③ 悬置（18.7–27.8s）：Schläfli 记号浮现，弦乐退到只剩持续低音；
               四元素退向两侧，世界突然空出来。
            ④ 消融（27.8–34.1s）：炼金术刻度环缓慢旋转后化开，像一层被擦掉的
               羊皮纸，噪声落到最低——为 Atomos 让出全部空间。
            ⑤ 降临（34.1–47.9s）：圆号长音首次出现，Atomos 光球由内向外点亮；
               结尾只留一颗光球与一次极缓的环绕镜头，然后沉入黑场。
高潮卡点：  约 35.0s —— Atomos 光球在正中央点亮（圆号长音入）；
            次高点约 19.5s —— 底部 Schläfli 记号 {3,3} {4,3} {3,4} {3,5} 落下。
真实时间轴（V3 特效版，按代码 run_time 累加，总时长 47.9s）：
  0.0 黑场淡入 + HUD / 0.9 火的正四面体点亮 / 6.1 土·气·水依次点亮
  / 13.2 印章「几何原子」+ 脉冲 + 抖动 + 碎屑 / 14.1 四面体拆解（面片沿法向外移）
  / 15.7 重构 / 18.7 底部 Schläfli 铭文 + 放大镜 / 20.2 逐项扫描 {3,3}→{3,5}
  / 23.4 元素标签隐去 / 24.8 四元素退向两侧并彻底淡出
  / 27.8 炼金刻度环独占画面、缓慢自转 / 29.4 历史锚点：德谟克利特
  / 32.5 圆环消融 / 34.1 Atomos 光球点亮 / 35.7 尺度穿刺（冲出画面）
  / 37.2 ατομος + Atomos · indivisible / 38.2 金句定格
  / 40.6 镜头微调 + 缓慢环绕 / 47.0 全部退场，缓入全黑
------------------------------------------------------------------
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manim import (
    ORIGIN,
    PI,
    RIGHT,
    TAU,
    UP,
    AnimationGroup,
    Circle,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    ReplacementTransform,
    Sphere,
    ThreeDScene,
    VGroup,
    rate_functions,
)

from common import (
    EASE,
    ERA_PALETTES,
    FORMULA_COLOR,
    INSCRIPTION_Y,
    apply_era,
    build_hud,
    camera_axes,
    clear_updaters_recursive,
    close_to_black,
    cue,
    en_text,
    inscription,
    lock_hud,
    lock_only,
    make_glow_cloud,
    make_platonic,
    make_stardust,
    mix_colors,
    open_from_black,
    project_xy,
    q,
    safe_report,
    zh_text,
)
from vfx import (
    PURE_WHITE,
    STAMP_AMBER,
    camera_shake,
    card_in,
    debris,
    history_card,
    make_lens,
    make_stamp,
    pulse_rings,
    quote_card,
    scan_highlight,
    zoom_through,
)

ERA = "I"
PAL = ERA_PALETTES[ERA]
BG = PAL["bg"]
GOLD = PAL["accent"]
EMBER = PAL["aux"][0]
IVORY = PAL["aux"][1]

# 四元素：正多面体类型 / 中文 / 配色 / 屏幕坐标 (x, y) / 景深（正 = 靠近镜头）
ELEMENT_SPECS = [
    ("tetrahedron", "火", GOLD, (-4.15, 0.55), 0.55),
    ("cube", "土", EMBER, (-1.40, 0.55), -0.40),
    ("octahedron", "气", IVORY, (1.40, 0.55), 0.20),
    ("icosahedron", "水", mix_colors(BG, GOLD, 0.62), (4.15, 0.55), -0.55),
]
EDGE = 1.35
LABEL_Y = -0.85


def spin(mob, rate: float = 0.30) -> None:
    """让多面体绕自身中心缓慢自转（退场前务必 clear_updaters_recursive）。"""

    def updater(m, dt):
        m.rotate(dt * rate, axis=UP, about_point=m.get_center())

    mob.add_updater(updater)


def exploded_copy(solid, dist: float = 0.62) -> VGroup:
    """把每个面沿自身中心方向外移 —— 正多面体的"拆解"。"""
    out = solid.copy()
    clear_updaters_recursive(out)
    for face in out:
        center = face.get_center()
        norm = float(np.linalg.norm(center))
        if norm > 1e-6:
            face.shift(center / norm * dist)
    return out


def build_alchemy_rings() -> VGroup:
    """克制的炼金术几何：同心刻度环（先建在世界 z = 0 平面，再转向镜头）。"""
    rings = VGroup()
    for radius, width in ((2.05, 1.1), (1.62, 1.7), (1.10, 1.0)):
        rings.add(
            Circle(
                radius=radius,
                color=mix_colors(BG, GOLD, 0.72),
                stroke_width=width,
                fill_opacity=0.0,
            )
        )
    for i in range(24):
        angle = TAU * i / 24
        inner = np.array([2.05 * np.cos(angle), 2.05 * np.sin(angle), 0.0])
        outer = np.array([2.27 * np.cos(angle), 2.27 * np.sin(angle), 0.0])
        rings.add(
            Line(
                inner,
                outer,
                stroke_width=1.3,
                color=mix_colors(BG, GOLD, 0.88),
            )
        )
    return rings


def face_camera(rings: VGroup, view: np.ndarray) -> np.ndarray:
    """把刻度环所在平面旋到与视线垂直（正对镜头），返回该平面的法向。"""
    z = np.array([0.0, 0.0, 1.0])
    target = -view  # 环面法向朝向镜头
    axis = np.cross(z, target)
    norm = float(np.linalg.norm(axis))
    if norm > 1e-8:
        rings.rotate(
            float(np.arccos(np.clip(np.dot(z, target), -1.0, 1.0))),
            axis=axis / norm,
        )
    return target


def flat_sphere(radius: float, color: str, opacity: float) -> Sphere:
    """不带 3D 冷色着色的实心球。

    Manim 的 shade_in_3d 会按光源方向给每个面乘一个偏冷的亮度系数，暖白/暗金
    会被压成冷蓝；这里显式关闭着色并重新指定填充色。
    """
    sphere = Sphere(center=ORIGIN, radius=radius, stroke_width=0)
    sphere.set_fill(color, opacity=opacity)
    sphere.set_stroke(width=0)
    for mob in sphere.get_family():
        mob.shade_in_3d = False
    return sphere


def build_atomos_cloud(radius: float = 1.05) -> Group:
    """Atomos 表面的发光点云（固定种子 np.random.default_rng(42)）。"""
    rng = np.random.default_rng(42)
    count = q(520, 1400)
    dirs = rng.normal(size=(count, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    return make_glow_cloud(
        dirs * radius,
        color=GOLD,
        bg=BG,
        core_px=2.4,
        halo_px=6.5,
        halo_strength=0.30,
    )


class ClassicalElements(ThreeDScene):
    """Act 1 · 远古哲思：四元素与不可分之微粒（3D）。

    子画面：① 火·土·气·水四种正多面体依次点亮 → ② 四面体拆解与重构
    → ③ Schläfli 铭文 + 元素退向两侧 → ④ 炼金刻度环消融过渡
    → ⑤ Atomos 光球降临 → ⑥ 收尾淡出到全黑。
    """

    def construct(self) -> None:
        apply_era(self, ERA)
        self.set_camera_orientation(phi=68 * PI / 180, theta=-38 * PI / 180)
        # 相机旋转矩阵在首帧渲染前是过期的，必须先刷新，否则屏幕坐标换算全错
        self.renderer.camera.reset_rotation_matrix()
        right, up = camera_axes(self)
        view = np.asarray(self.renderer.camera.get_rotation_matrix()[2], dtype=float)

        plaque, bar = build_hud(
            1,
            "c. 400 BCE · 四元素与微粒",
            "Classical Elements & Atomos",
            ERA,
        )
        # 底部铭文延后出现：只登记为固定在镜头平面，不加入场景
        # 拆成 4 个独立符号（每个高 0.31 ≤ 0.36），便于逐项扫描高亮
        ins = VGroup(
            *[
                inscription(sym, font_size=30, color=FORMULA_COLOR)
                for sym in (r"\{3,3\}", r"\{4,3\}", r"\{3,4\}", r"\{3,5\}")
            ]
        )
        ins.arrange(RIGHT, buff=0.26)
        ins.move_to([0.0, INSCRIPTION_Y, 0.0])
        lock_only(self, ins)

        stardust = make_stardust(
            n=q(70, 150),
            seed=11,
            color=GOLD,
            bg=BG,
            x_range=(-6.45, 6.45),
            y_range=(-2.50, 2.50),
            size_px=q(1.6, 2.4),
            strength=(0.04, 0.22),
        )
        # 开场即在场的 HUD：标牌 + 时间条 + 星尘
        lock_hud(self, plaque, bar, stardust)

        # ── 0.0s 黑场淡入 + HUD ───────────────────────────────────────
        open_from_black(self, FadeIn(plaque), FadeIn(bar), run_time=0.9)

        # ── 元素与标签容器 ───────────────────────────────────────────
        solids: list[VGroup] = []
        labels: list = []
        for kind, char, color, (sx, sy), depth in ELEMENT_SPECS:
            solid = make_platonic(
                kind,
                edge_length=EDGE,
                color=color,
                fill_opacity=0.13,
                stroke_width=2.0,
            )
            self.place_on_screen(solid, sx, sy, depth)
            label = zh_text(char, font_size=22, color=color)
            label.move_to([sx, LABEL_Y, 0.0])
            lock_only(self, label)
            solids.append(solid)
            labels.append(label)

        # ── 0.9s 火 · 正四面体点亮 ───────────────────────────────────
        self.play(
            ReplacementTransform(solids[0].copy().scale(0.02), solids[0]),
            run_time=1.5,
            rate_func=EASE,
        )  # → 2.4
        spin(solids[0], rate=0.34)
        self.play(FadeIn(labels[0], run_time=0.8), run_time=0.9, rate_func=EASE)  # → 3.3
        self.wait(2.8)  # → 6.1

        # ── 6.1s 土 · 气 · 水依次点亮 ─────────────────────────────────
        for solid in solids[1:]:
            self.play(
                ReplacementTransform(solid.copy().scale(0.02), solid),
                run_time=1.0,
                rate_func=EASE,
            )
        for solid in solids[1:]:
            spin(solid, rate=0.30)
        self.play(
            LaggedStart(
                *[FadeIn(lab, run_time=0.6) for lab in labels[1:]],
                lag_ratio=0.18,
            ),
            run_time=1.1,
            rate_func=EASE,
        )  # → 10.2
        self.wait(3.0)  # → 13.2

        # ── 13.2s 四面体拆解：几何崩解（印章 + 脉冲 + 抖动 + 碎屑）────
        for solid in solids:
            clear_updaters_recursive(solid)
        originals = [solid.copy() for solid in solids]  # 重构目标：原始几何
        exploded = [exploded_copy(solid) for solid in solids]

        # 印章「几何原子」：落在四元素下方的空白带，不遮挡任何多面体
        stamp_geo = make_stamp("几何原子", color=STAMP_AMBER, font_size=30)
        stamp_geo.move_to([0.0, -1.58, 0.0])
        lock_only(self, stamp_geo)
        cue(self, "stamp", dt=0.0)
        pulse_geo = pulse_rings(
            [0.0, -1.58, 0.0],
            color=STAMP_AMBER,
            n=2,
            r0=0.12,
            r1=0.80,
            stroke=2.8,
            run_time=0.8,
        )
        lock_only(self, pulse_geo.mobject)
        shake_geo = camera_shake(self, amp=0.03, run_time=0.40, seed=7)
        burst_geo = debris(
            point=[0.0, 0.55, 0.0],
            n=18,
            color=STAMP_AMBER,
            speed=1.2,
            run_time=1.4,
            scene=self,
            sound="crack",
        )
        lock_only(self, burst_geo.mobject)
        self.play(
            AnimationGroup(
                FadeIn(
                    stamp_geo,
                    scale=0.45,
                    run_time=0.45,
                    rate_func=rate_functions.ease_out_back,
                ),
                pulse_geo,
                shake_geo,
                burst_geo,
            ),
            run_time=0.9,
        )  # → 14.1
        self.play(
            LaggedStart(
                *[
                    ReplacementTransform(solid, boom, run_time=1.2)
                    for solid, boom in zip(solids, exploded)
                ],
                lag_ratio=0.12,
            ),
            run_time=1.6,
            rate_func=EASE,
        )  # → 15.7

        # ── 15.7s 重构 ───────────────────────────────────────────────
        self.play(
            LaggedStart(
                *[
                    ReplacementTransform(boom, back, run_time=1.2)
                    for boom, back in zip(exploded, originals)
                ],
                lag_ratio=0.12,
            ),
            run_time=1.6,
            rate_func=EASE,
        )  # → 17.3
        solids = originals  # 场景中现在的对象就是 originals
        for solid in solids:
            spin(solid, rate=0.30)
        # 印章退场：几何崩解的断言已成立，让出位置给 Schläfli 放大镜
        self.play(FadeOut(stamp_geo, run_time=0.6), run_time=0.7)  # → 18.0
        self.wait(0.7)  # → 18.7

        # ── 18.7s 底部 Schläfli 记号 + 局部放大镜 + 逐项扫描 ──────────
        lens_schl = make_lens(
            ins[0],
            center=[0.0, -1.62, 0.0],
            radius=0.86,
            scale=2.6,
            color=GOLD,
            connect=True,
        )
        lock_only(self, lens_schl)
        self.play(
            FadeIn(ins, run_time=1.1),
            FadeIn(lens_schl, run_time=1.1),
            run_time=1.5,
            rate_func=EASE,
        )  # → 20.2
        self.play(
            scan_highlight(ins, color=PURE_WHITE, lag_ratio=0.18, run_time=1.1),
            run_time=1.2,
        )  # → 21.4
        self.wait(2.0)  # → 23.4

        # ── 23.4s 元素标签隐去 + 底部铭文退场 ────────────────────────
        self.play(
            LaggedStart(
                *[FadeOut(lab, run_time=0.9) for lab in labels],
                lag_ratio=0.10,
            ),
            FadeOut(ins, run_time=1.0),
            FadeOut(lens_schl, run_time=0.7),
            run_time=1.4,
            rate_func=EASE,
        )  # → 24.8

        # ── 24.8s 四元素退向两侧（仍在画面边缘，与 Atomos 对峙）──────
        for solid in solids:
            clear_updaters_recursive(solid)
        retreat = []
        for solid, (_kind, _char, _color, (sx, _sy), _d) in zip(solids, ELEMENT_SPECS):
            moved = solid.copy()
            moved.shift(right * (-1.0 if sx < 0 else 1.0))
            moved.fade(0.55)  # 退向两侧的同时压暗，避免抢占 Atomos 的注意力
            retreat.append(moved)
        self.play(
            LaggedStart(
                *[
                    ReplacementTransform(solid, back, run_time=1.2)
                    for solid, back in zip(solids, retreat)
                ],
                lag_ratio=0.12,
            ),
            run_time=1.6,
            rate_func=EASE,
        )  # → 26.4

        # ── 26.4s 四元素彻底淡出（炼金术世界尚未登场，先把画面清空）──
        self.play(
            LaggedStart(
                *[FadeOut(m, run_time=1.0) for m in retreat],
                lag_ratio=0.08,
            ),
            run_time=1.4,
            rate_func=EASE,
        )  # → 27.8

        # ── 27.8s 炼金术刻度环出现（正对镜头，缓慢自转）+ 历史锚点 ────
        rings = build_alchemy_rings()
        ring_normal = face_camera(rings, view)
        card_demo = history_card(
            "c. 400 BCE",
            "德谟克利特",
            "Democritus",
            "c. 460 – 370 BCE",
            "阿布德拉",
            era="I",
            big_size=42,
        )
        card_demo.move_to([4.35, 0.15, 0.0])
        lock_only(self, card_demo)
        self.play(
            ReplacementTransform(rings.copy().scale(0.05).set_opacity(0.0), rings),
            run_time=1.6,
            rate_func=EASE,
        )  # → 29.4
        self.play(card_in(card_demo), run_time=0.9)  # → 30.3
        rings.add_updater(
            lambda m, dt: m.rotate(dt * 0.12, axis=ring_normal, about_point=ORIGIN)
        )
        self.wait(2.2)  # → 32.5

        # ── 32.5s 刻度环消融（画面只剩炼金术几何，交给 Atomos 接管）────
        clear_updaters_recursive(rings)
        self.play(
            ReplacementTransform(rings, rings.copy().scale(1.14).set_opacity(0.0)),
            FadeOut(card_demo, run_time=0.8),
            run_time=1.6,
            rate_func=EASE,
        )  # → 34.1

        # ── 34.1s Atomos 光球降临 ────────────────────────────────────
        shell = flat_sphere(1.05, GOLD, 0.16)
        core = flat_sphere(0.34, IVORY, 0.65)
        cloud = build_atomos_cloud(1.05)
        self.play(
            ReplacementTransform(shell.copy().scale(0.02), shell),
            ReplacementTransform(core.copy().scale(0.02), core),
            ReplacementTransform(cloud.copy().scale(0.02), cloud),
            run_time=1.6,
            rate_func=EASE,
        )  # → 35.7

        # ── 尺度穿刺：原子放大冲出画面，余下星海 ────────────────────────
        self.play(
            *zoom_through(
                self,
                center=ORIGIN,
                factor=6.0,
                run_time=0.9,
                peak=0.45,
                exclude=[plaque, bar, stardust],
            ),
            run_time=0.9,
        )  # → 36.6
        self.play(
            FadeOut(shell),
            FadeOut(core),
            FadeOut(cloud),
            run_time=0.6,
        )  # → 37.2

        # ── 37.2s ατομος 标签 + 金句定格（固定在镜头平面，不随相机倾斜）─
        greek = en_text("ατομος", font_size=34, color=IVORY)
        greek.move_to([0.0, 1.78, 0.0])
        sub = en_text("Atomos · indivisible", font_size=18, color="#9AA7B8")
        sub.move_to([0.0, -1.98, 0.0])
        quote_atom = quote_card(
            "万物由不可再分的微粒组成",
            "atomos — that which cannot be cut",
            color=IVORY,
            size=30,
        )
        quote_atom.move_to([0.0, -0.72, 0.0])
        lock_only(self, greek, sub, quote_atom)
        self.play(
            FadeIn(greek, run_time=0.9),
            FadeIn(sub, run_time=0.9),
            run_time=1.0,
            rate_func=EASE,
        )  # → 38.2
        self.play(FadeIn(quote_atom, run_time=0.8), run_time=1.0)  # → 39.2
        self.wait(1.4)  # → 40.6

        # ── 40.6s 镜头微调 + 缓慢环绕 ────────────────────────────────
        self.move_camera(phi=72 * PI / 180, theta=-30 * PI / 180, run_time=1.8)  # → 42.4
        self.begin_ambient_camera_rotation(rate=0.11)
        self.wait(3.6)  # → 46.0
        self.stop_ambient_camera_rotation()
        self.wait(1.0)  # → 47.0

        print("SAFE(ClassicalElements):", safe_report(plaque, bar, greek, sub))

        # ── 47.0s 收尾：全部退场 + 淡出到全黑 ────────────────────────
        close_to_black(
            self,
            FadeOut(quote_atom),
            FadeOut(greek),
            FadeOut(sub),
            FadeOut(bar),
            FadeOut(plaque),
            run_time=0.9,
        )  # → 47.9

    # ── 工具：把物体放到指定的"屏幕坐标"（含透视迭代修正）────────────
    def place_on_screen(self, mob, sx: float, sy: float, depth: float = 0.0) -> None:
        """在当前相机下把 mob 放到屏幕坐标 (sx, sy)，depth 为沿视线的景深。"""
        self.renderer.camera.reset_rotation_matrix()
        right, up = camera_axes(self)
        view = np.asarray(self.renderer.camera.get_rotation_matrix()[2], dtype=float)
        pos = right * sx + up * sy + view * depth
        for _ in range(6):
            mob.move_to(pos)
            proj = project_xy(self, [mob.get_center()])[0]
            err = np.array([sx - float(proj[0]), sy - float(proj[1])])
            if float(np.linalg.norm(err)) < 1e-3:
                break
            pos = pos + right * err[0] + up * err[1]
        mob.move_to(pos)
