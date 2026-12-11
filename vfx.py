# -*- coding: utf-8 -*-
"""
vfx.py — V3 高爽度特效工具箱（纯 2D Manim，不引入 3D 建模）

四类能力：
  A. 冲突与崩塌：make_stamp / stamp_slam / pulse_rings / camera_shake /
                make_shards_disc / shatter / debris / flash
  B. 多视图联动：scan_on / scan_highlight（瀑布流点亮）、
                make_lens（画中画放大圈）、make_counter + roll_counter（数值狂飙）
  C. 尺度跨越：zoom_through（缩放穿刺）/ collapse（向心坍缩）
  D. 历史锚点：history_card / quote_card / chapter_card

约定：
  * 所有函数返回「动画」或「动画列表」，由调用方放进 self.play(...)。
  * 返回的动画自带 run_time / rate_func —— 调用方不要再给 play() 传 rate_func；
    需要整体拉长 / 缩短时只传 run_time=（会等比缩放）。
  * 需要拟音的函数内部已调用 cue()，时间会自动落到 output/sfx/<Scene>.json。
  * 中文一律走 Text（Noto Serif SC / Noto Sans SC），绝不进 Tex / MathTex。
"""

from __future__ import annotations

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
    AnimationGroup,
    AnnularSector,
    Circle,
    Create,
    DashedLine,
    DecimalNumber,
    FadeIn,
    Group,
    LaggedStart,
    Line,
    Mobject,
    Rectangle,
    Restore,
    RoundedRectangle,
    Text,
    UpdateFromAlphaFunc,
    VGroup,
    config,
    linear,
    rate_functions,
    there_and_back,
)

from common import (
    ERA_PALETTES,
    TEXT_MAIN,
    TEXT_SUB,
    camera_axes,
    cue,
    en_text,
    make_glow_dot,
    make_soft_blob,
    set_glow_alpha,
    zh_text,
)

# ───────────────────────────── 调色 ─────────────────────────────
STAMP_RED = "#FF4B3A"  # 冲突印章：朱红
STAMP_AMBER = "#FFB627"  # 强调印章：琥珀金
PURE_WHITE = "#FFFFFF"


def _screen_axes(scene):
    """画面右 / 上方向（2D 场景为坐标轴，3D 场景取相机平面）。"""
    if hasattr(scene, "add_fixed_in_frame_mobjects"):
        return camera_axes(scene)
    return np.array(RIGHT, dtype=float), np.array(UP, dtype=float)


# ═════════════════════════════ A. 冲突与崩塌 ═════════════════════════════
def make_stamp(
    text: str,
    sub: str | None = None,
    color: str = STAMP_RED,
    font_size: int = 34,
    angle: float = -6.0,
    pad_x: float = 0.30,
    pad_y: float = 0.16,
) -> VGroup:
    """高对比印章标签：双线框 + 衬线粗体字（可带一行英文小字）。angle 为倾斜角度。"""
    title = Text(text, font="Noto Serif SC", weight=BOLD, font_size=font_size, color=color)
    inner = VGroup(title)
    if sub:
        inner.add(en_text(sub, font_size=14, color=color).set_opacity(0.85))
    inner.arrange(DOWN, buff=0.09)
    w, h = inner.width + 2 * pad_x, inner.height + 2 * pad_y
    outer = RoundedRectangle(
        corner_radius=0.07, width=w, height=h, stroke_color=color, stroke_width=3.4
    )
    frame2 = RoundedRectangle(
        corner_radius=0.04, width=w - 0.12, height=h - 0.12, stroke_color=color, stroke_width=1.1
    )
    stamp = VGroup(outer, frame2, inner)
    stamp.rotate(angle * DEGREES)
    stamp.set_z_index(40)
    return stamp


def pulse_rings(
    point=ORIGIN,
    color: str = STAMP_RED,
    n: int = 3,
    r0: float = 0.18,
    r1: float = 1.9,
    stroke: float = 3.2,
    run_time: float = 0.75,
) -> UpdateFromAlphaFunc:
    """瞬时高亮脉冲波纹：n 圈依次向外扩散并淡出。"""
    rings = VGroup(
        *[Circle(radius=r0, color=color, stroke_width=stroke).move_to(point) for _ in range(n)]
    )

    def upd(group, a):
        for i, ring in enumerate(rings):
            la = float(np.clip(a * (1.0 + 0.35 * (n - 1)) - i * 0.35, 0.0, 1.0))
            e = 1.0 - (1.0 - la) ** 3
            ring.become(
                Circle(
                    radius=r0 + (r1 - r0) * e,
                    color=color,
                    stroke_width=stroke * (1.0 - 0.6 * e),
                ).move_to(point)
            )
            ring.set_stroke(opacity=0.85 * (1.0 - la) if la > 0 else 0.0)

    return UpdateFromAlphaFunc(rings, upd, run_time=run_time, rate_func=linear, remover=True)


def camera_shake(
    scene, amp: float = 0.05, run_time: float = 0.38, seed: int = 0
) -> UpdateFromAlphaFunc:
    """极轻微画面抖动：把当前场景里所有对象沿画面平面随机平移，指数衰减并精确复位。"""
    rng = np.random.default_rng(seed)
    state = {"prev": np.zeros(3), "targets": None}

    def upd(m, a):
        if state["targets"] is None:
            state["targets"] = [mob for mob in scene.mobjects if mob is not m]
        k = (1.0 - a) ** 1.5
        off = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), 0.0]) * amp * k
        delta = off - state["prev"]
        right, up = _screen_axes(scene)
        vec = right * delta[0] + up * delta[1]
        for mob in state["targets"]:
            mob.shift(vec)
        state["prev"] = off

    return UpdateFromAlphaFunc(Mobject(), upd, run_time=run_time, rate_func=linear, remover=True)


def flash(
    scene, color: str = PURE_WHITE, peak: float = 0.85, run_time: float = 0.45
) -> UpdateFromAlphaFunc:
    """瞬时闪白 / 闪色（冲击瞬间用）：12% 处达到峰值，之后快速衰减。"""
    rect = Rectangle(
        width=config.frame_width + 0.6,
        height=config.frame_height + 0.6,
        stroke_width=0,
        fill_color=color,
        fill_opacity=0.0,
    )
    rect.set_z_index(95)
    if hasattr(scene, "add_fixed_in_frame_mobjects"):
        scene.add_fixed_in_frame_mobjects(rect)

    def upd(m, a):
        if a < 0.12:
            m.set_fill(color, opacity=peak * (a / 0.12))
        else:
            m.set_fill(color, opacity=peak * (1.0 - (a - 0.12) / 0.88) ** 2.2)

    return UpdateFromAlphaFunc(rect, upd, run_time=run_time, rate_func=linear, remover=True)


def stamp_slam(
    scene,
    stamp: VGroup,
    run_time: float = 0.46,
    shake: float = 0.045,
    rings: bool = True,
    flash_peak: float = 0.0,
    sound: str = "stamp",
) -> AnimationGroup:
    """印章砸下：2.4 倍 → 1 倍（回弹）+ 脉冲波纹 + 画面抖动（可选闪白）。返回单个动画组。"""
    cue(scene, sound, dt=run_time * 0.42)
    stamp.save_state()
    stamp.scale(2.4).set_opacity(0.0)
    anims = [Restore(stamp, rate_func=rate_functions.ease_out_back, run_time=run_time)]
    if rings:
        anims.append(
            pulse_rings(stamp.get_center(), color=stamp[0].get_stroke_color(), run_time=0.75)
        )
    if shake > 0:
        anims.append(camera_shake(scene, amp=shake, run_time=0.36, seed=7))
    if flash_peak > 0:
        anims.append(flash(scene, peak=flash_peak, run_time=0.4))
    return AnimationGroup(*anims)


def make_shards_disc(
    center=ORIGIN,
    radius: float = 1.0,
    rings: int = 3,
    sectors: int = 9,
    color: str = "#C7D6E8",
    fill_opacity: float = 0.10,
    stroke_width: float = 1.5,
    seed: int = 5,
) -> VGroup:
    """把一个实心圆盘切成环形扇区碎片（外圈更碎、边界带抖动），用于「旧模型崩塌」。"""
    rng = np.random.default_rng(seed)
    shards = VGroup()
    edges = np.linspace(0.0, radius, rings + 1)
    for r_i in range(rings):
        r_in, r_out = float(edges[r_i]), float(edges[r_i + 1])
        n_sec = sectors + (rings - 1 - r_i) * 2
        base = rng.uniform(0, TAU)
        angs = base + np.linspace(0, TAU, n_sec + 1) + rng.uniform(-0.10, 0.10, n_sec + 1)
        for s in range(n_sec):
            a0, a1 = float(angs[s]), float(angs[s + 1])
            shard = AnnularSector(
                inner_radius=r_in,
                outer_radius=r_out,
                angle=(a1 - a0),
                start_angle=a0,
                color=color,
                fill_opacity=fill_opacity,
                stroke_width=stroke_width,
            )
            shard.shift(center)
            shards.add(shard)
    return shards


def shatter(
    shards: VGroup,
    center=ORIGIN,
    run_time: float = 0.9,
    spread: float = 1.0,
    spin: float = 1.4,
    seed: int = 2,
    scene=None,
    sound: str | None = "crack",
) -> UpdateFromAlphaFunc:
    """裂纹击碎：每片沿「自身重心 − 爆心」方向飞出，带自转与淡出，结束后自动移除。

    传入 scene 时自动登记拟音（默认 crack）。
    """
    if scene is not None and sound:
        cue(scene, sound, dt=0.0)
    rng = np.random.default_rng(seed)
    data = []
    center = np.array(center, dtype=float)
    for sh in shards:
        d = sh.get_center() - center
        norm = float(np.linalg.norm(d))
        if norm > 1e-6:
            d = d / norm
        else:
            ang = rng.uniform(0, TAU)
            d = np.array([np.cos(ang), np.sin(ang), 0.0])
        dist = spread * rng.uniform(0.9, 2.3) * (0.55 + norm)
        rot = rng.uniform(-spin, spin) * PI
        data.append(
            (sh, sh.copy(), d, dist, rot, sh.get_fill_opacity(), sh.get_stroke_opacity())
        )

    def upd(group, a):
        e = 1.0 - (1.0 - a) ** 3
        f = (1.0 - a) ** 1.2
        for sh, start, d, dist, rot, fo, so in data:
            sh.become(start)
            sh.shift(d * dist * e)
            sh.rotate(rot * e)
            sh.set_fill(opacity=fo * f)
            sh.set_stroke(opacity=so * f)

    return UpdateFromAlphaFunc(shards, upd, run_time=run_time, rate_func=linear, remover=True)


def debris(
    point=ORIGIN,
    n: int = 22,
    color: str = STAMP_AMBER,
    speed: float = 2.4,
    run_time: float = 0.8,
    size: float = 0.035,
    seed: int = 4,
    direction: float | None = None,
    spread: float = TAU,
    scene=None,
    sound: str | None = None,
) -> UpdateFromAlphaFunc:
    """发光碎屑喷射。direction=None 时向四周；给定角度（弧度）时在 spread 范围内呈扇形喷出。

    传入 scene 且 sound 非空时登记拟音。
    """
    if scene is not None and sound:
        cue(scene, sound, dt=0.0)
    rng = np.random.default_rng(seed)
    point = np.array(point, dtype=float)
    dots = VGroup(
        *[
            make_glow_dot(point, radius=size * rng.uniform(0.6, 1.4), color=color, halos=2)
            for _ in range(n)
        ]
    )
    dirs, dist = [], []
    for _ in range(n):
        if direction is None:
            ang = rng.uniform(0, TAU)
        else:
            ang = direction + rng.uniform(-spread / 2, spread / 2)
        dirs.append(np.array([np.cos(ang), np.sin(ang), 0.0]))
        dist.append(speed * rng.uniform(0.35, 1.0) * run_time)

    def upd(group, a):
        e = 1.0 - (1.0 - a) ** 2.4
        f = (1.0 - a) ** 1.4
        for i, d in enumerate(dots):
            d.move_to(point + dirs[i] * dist[i] * e)
            set_glow_alpha(d, f)

    return UpdateFromAlphaFunc(dots, upd, run_time=run_time, rate_func=linear, remover=True)

# ═════════════════════════════ B. 多视图联动 ═════════════════════════════
def scan_on(
    mobs,
    lag_ratio: float = 0.12,
    scale: float = 1.12,
    run_time: float = 0.6,
    scene=None,
    sound: str | None = "tick",
) -> LaggedStart:
    """瀑布流点亮：依次放大淡入（像扫描仪逐格亮起 / 骨牌）。传入 scene 时登记拟音。"""
    if scene is not None and sound:
        cue(scene, sound, dt=0.0, n=len(mobs))
    return LaggedStart(
        *[FadeIn(m, scale=scale) for m in mobs], lag_ratio=lag_ratio, run_time=run_time
    )


def scan_highlight(
    mobs, color: str = PURE_WHITE, lag_ratio: float = 0.10, run_time: float = 0.7
) -> LaggedStart:
    """扫描线掠过：依次高亮再回落（不改变最终状态）。"""
    return LaggedStart(
        *[m.animate(rate_func=there_and_back).set_color(color) for m in mobs],
        lag_ratio=lag_ratio,
        run_time=run_time,
    )


def make_lens(
    source,
    center,
    radius: float = 0.95,
    scale: float = 2.4,
    color: str = "#38E8FF",
    connect: bool = True,
) -> Group:
    """画中画局部放大圈：把 source 的副本放大后放进圆框，并用虚线引线连回原位。

    注意：Manim 没有裁剪蒙版，圈内是 source 的「放大副本」而不是画面裁切，
    所以 source 应是形状简单的小对象（电子、原子核、轨道瓣、谱线等）。
    """
    content = source.copy()
    content.scale(scale)
    lim = radius * 1.55
    if content.width > lim:
        content.scale(lim / content.width)
    if content.height > lim:
        content.scale(lim / content.height)
    content.move_to(center)
    ring = Circle(radius=radius, color=color, stroke_width=2.2).move_to(center)
    ring2 = Circle(radius=radius + 0.07, color=color, stroke_width=0.8).move_to(center)
    ring2.set_stroke(opacity=0.45)
    lens = Group(ring2, ring, content)
    if connect:
        src_c = np.array(source.get_center(), dtype=float)
        d = src_c - np.array(center, dtype=float)
        norm = float(np.linalg.norm(d))
        if norm > radius + 0.1:
            start = np.array(center, dtype=float) + d / norm * radius
            lead = DashedLine(start, src_c, dash_length=0.08, color=color, stroke_width=1.2)
            lead.set_stroke(opacity=0.6)
            mark = Circle(
                radius=float(np.clip(source.width * 0.6, 0.12, 0.24)),
                color=color,
                stroke_width=1.4,
            ).move_to(src_c)
            lens.add(lead, mark)
    lens.set_z_index(30)
    return lens


def make_counter(
    value: float,
    decimals: int = 0,
    font_size: int = 32,
    color: str = TEXT_MAIN,
    unit: str | None = None,
    unit_font_size: int = 20,
) -> VGroup:
    """数值读数：DecimalNumber（LaTeX 数字）+ 可选单位（Text）。

    返回 VGroup，带 .num 属性（DecimalNumber）。单位放在数值右侧；
    数值滚动时数字会向右生长，单位请留出余量或在滚动结束后再淡入。
    """
    num = DecimalNumber(value, num_decimal_places=decimals, font_size=font_size, color=color)
    grp = VGroup(num)
    if unit:
        grp.add(en_text(unit, font_size=unit_font_size, color=color).set_opacity(0.85))
        grp.arrange(RIGHT, buff=0.09, aligned_edge=DOWN)
    grp.num = num
    grp.set_z_index(20)
    return grp


def roll_counter(
    counter: VGroup,
    start: float,
    end: float,
    run_time: float = 1.2,
    rate_func=rate_functions.ease_out_cubic,
    scene=None,
    sound: str | None = "roll",
) -> UpdateFromAlphaFunc:
    """数值狂飙：从 start 滚到 end 并定格（先快后慢）。传入 scene 时登记拟音。

    注意：set_value 会重建 DecimalNumber 的子对象树，滚动期间不要对同一个读数
    同时播放 FadeIn / Transform（会因 family 失配报错）；先淡入、再滚动。
    """
    if scene is not None and sound:
        cue(scene, sound, dt=0.0)
    num = counter.num

    def upd(m, a):
        num.set_value(start + (end - start) * a)

    return UpdateFromAlphaFunc(Mobject(), upd, run_time=run_time, rate_func=rate_func, remover=True)


# ═════════════════════════════ C. 尺度跨越 ═════════════════════════════
def zoom_through(
    scene,
    center=ORIGIN,
    factor: float = 7.0,
    run_time: float = 0.9,
    color: str = PURE_WHITE,
    peak: float = 0.9,
    exclude=(),
    sound: str = "whoosh",
) -> list:
    """尺度穿刺：全场围绕 center 放大 factor 倍（加速冲出画面），同时一次闪白。

    适合「从宏观现象一眼钻进微观规律」。exclude 中的对象保持不动。返回动画列表。
    """
    cue(scene, sound, dt=0.0)
    anims = []
    for mob in list(scene.mobjects):
        if any(mob is ex for ex in exclude):
            continue
        anims.append(
            mob.animate(rate_func=rate_functions.ease_in_cubic).scale(factor, about_point=center)
        )
    if peak > 0:
        anims.append(flash(scene, color=color, peak=peak, run_time=run_time))
    return anims


def collapse(
    mobs,
    center=ORIGIN,
    run_time: float = 0.8,
    scale: float = 0.04,
    scene=None,
    sound: str | None = "whoosh",
) -> UpdateFromAlphaFunc:
    """向心坍缩：所有元素猛地缩向一点（先慢后快），结束后由调用方 remove。"""
    if scene is not None and sound:
        cue(scene, sound, dt=0.0)
    center = np.array(center, dtype=float)
    # 直接保存并缩放每个家族成员的点阵（不用 become：Group / PMobject 没有 interpolate_color）
    saved = [(sm, sm.points.copy()) for m in mobs for sm in m.get_family()]

    def upd(group, a):
        k = max(scale, 1.0 - (1.0 - scale) * (a ** 2.2))
        for sm, pts in saved:
            if len(pts):
                sm.points = center + k * (pts - center)

    return UpdateFromAlphaFunc(Group(*mobs), upd, run_time=run_time, rate_func=linear)


# ═════════════════════════════ D. 历史锚点与金句 ═════════════════════════════
def history_card(
    year: str,
    name_zh: str,
    name_en: str,
    life: str,
    place_zh: str,
    era: str = "II",
    big_size: int = 58,
) -> VGroup:
    """历史锚点：巨大年份数字 + 姓名 + 生卒年 + 地点（克制、左对齐）。"""
    accent = ERA_PALETTES[era]["accent"]
    y = en_text(year, font_size=big_size, color=accent)
    nz = zh_text(name_zh, font_size=30, color=TEXT_MAIN)
    ne = en_text(name_en, font_size=15, color=TEXT_SUB)
    lf = en_text(life, font_size=14, color=accent).set_opacity(0.85)
    pl = zh_text(place_zh, font_size=16, color=TEXT_SUB)
    rule = Line(ORIGIN, RIGHT * max(y.width, 2.6), stroke_width=1.4, color=accent)
    rule.set_opacity(0.7)
    row = VGroup(nz, ne).arrange(RIGHT, buff=0.22, aligned_edge=DOWN)
    meta = VGroup(lf, pl).arrange(RIGHT, buff=0.26)
    card = VGroup(y, rule, row, meta).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    card.set_z_index(35)
    return card


def card_in(card: VGroup, shift=LEFT * 0.3) -> AnimationGroup:
    """历史锚点入场：年份先落，细线划开，姓名与生卒随后。"""
    return AnimationGroup(
        FadeIn(card[0], shift=shift, run_time=0.45),
        Create(card[1], run_time=0.5),
        FadeIn(VGroup(*card[2:]), shift=shift, run_time=0.5),
        lag_ratio=0.25,
    )


def quote_card(zh: str, en: str = "", color: str = TEXT_MAIN, size: int = 38) -> VGroup:
    """金句定格：上下两道细线夹住一行衬线大字（可带英文副句）。"""
    z = zh_text(zh, font_size=size, color=color)
    parts = VGroup(z)
    if en:
        parts.add(en_text(en, font_size=15, color=TEXT_SUB))
    parts.arrange(DOWN, buff=0.18)
    r1 = Line(LEFT * 0.5, RIGHT * 0.5, stroke_width=1.2, color=color).set_opacity(0.6)
    card = VGroup(r1, parts, r1.copy()).arrange(DOWN, buff=0.22)
    card.set_z_index(35)
    return card


def chapter_card(index_zh: str, title_zh: str, span_en: str, era: str = "III") -> VGroup:
    """篇章卡：如「下篇 / 编织化学键 / 1916 — 1931」。"""
    accent = ERA_PALETTES[era]["accent"]
    idx = zh_text(index_zh, font_size=20, color=accent)
    title = zh_text(title_zh, font_size=46, color=TEXT_MAIN)
    span = en_text(span_en, font_size=15, color=TEXT_SUB)
    rule = Line(LEFT * 1.2, RIGHT * 1.2, stroke_width=1.4, color=accent).set_opacity(0.75)
    card = VGroup(idx, rule, title, span).arrange(DOWN, buff=0.20)
    card.set_z_index(35)
    return card
