# -*- coding: utf-8 -*-
"""
act9_lewis_vb.py — Act 9 · 共价键理论（第一辑）：Lewis 八隅体 → 价键理论

  9A LewisOctet   [2D Scene]  1916 · 电子对与八隅体规则
      孤立主族原子的价电子与空槽位 → 共用电子对 → Lewis 结构式（H2O / CO2 / NH3）→ 八隅体
  9B ValenceBond  [2D Scene]  1927 · 价键理论（σ 键与 π 键）
      两个自旋相反的 1s 电子配对 → σ（头碰头）→ π（肩并肩）→ C=C = σ + π

科学来源（全部解析式 / 数值计算，无手绘假形状）：
  * 价电子排布：主族元素价电子数 H1 / C4 / N5 / O6；八隅体（H 为 2 电子稳定层）
  * Lewis 结构式：孤对电子用点、共用电子对用点对表示；每个原子外圈 8 个槽位（H 为 2）
  * 1s 电子云重叠：physics.h2_atomic_density（未相互作用极限）/ physics.h2_density（成键组合）
  * 2p 轨道瓣：physics.hydrogen_psi(2,1,0,...) 的等值面轮廓（真实节点、真实正负相位）
  * 自旋相反的两个电子配对 + 轨道最大重叠 = 共价键（Heitler–London, 1927）

Soundtrack Cue（配乐情绪与节拍建议）
  器乐   ：9A 用木管 + 竖琴的"书写感"配乐（点状短音＝一个价电子，成键处一记大提琴拨弦）；
            9B 换成低频脉冲 + 玻璃音色（σ 段极简、π 段加入两声部反向的琶音）。
  情绪弧线：①「点」孤立原子的价电子（稀疏、克制）→ ②「凑」电子奔向彼此（加速心跳）
            → ③「成对」共用电子对落定（暖钢琴和弦，全片唯一一次明确的和声解决）
            → ④「规则」八隅体点亮（弦乐齐鸣但音量极低）→ ⑤「叠加」σ + π 双键（弦乐全奏）
  节拍建议：每一个价电子点出现配一记短音（9A 共 16 个点，可稀疏处理）；
            电子奔向中点的动画配低音脉冲（约每 0.8 秒一次）；成对瞬间的和弦精确落在
            电子抵达中点那一帧；π 段两声部琶音分别落在上瓣 / 下瓣的重叠区。
  卡点预估（按本文件实测时间轴，480p15 预览）：
    9A LewisOctet  = 27.1 s —— 价电子排布成行 ≈ 00:03（凝视至 00:04），
                        两个 H 靠拢 ≈ 00:07–00:09，共用电子对落定 ≈ 00:10，
                        "shared pair = covalent bond" 铭文 ≈ 00:12，
                        Lewis 结构式三联展开 ≈ 00:16–00:20，Octet rule 铭文 ≈ 00:23，
                        终帧凝视 00:24–00:26，00:26.2 落黑。
    9B ValenceBond = 27.5 s —— 两个 1s 靠近 ≈ 00:04–00:07，自旋翻转（↑→↓）≈ 00:07，
                        电子配对成 σ ≈ 00:09，σ 铭文 ≈ 00:11，
                        π 瓣肩并肩重叠 ≈ 00:19，C=C = σ + π 铭文 ≈ 00:24，
                        终帧凝视 00:24–00:27，00:26.6 落黑。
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
    PI,
    RIGHT,
    UP,
    AnimationGroup,
    Arrow,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    MathTex,
    Polygon,
    Rotate,
    Scene,
    ValueTracker,
    VGroup,
)

import physics
import vfx
from common import (
    EASE,
    FORMULA_COLOR,
    TEXT_MAIN,
    DensityField,
    apply_era,
    build_hud,
    chem,
    chem_inscription,
    close_to_black,
    cue,
    en_text,
    fade_to_invisible,
    inscription,
    make_glow_dot,
    open_from_black,
    q,
    safe_report,
)

# ─────────────────────────── 配色 ───────────────────────────
BG = "#04060D"
ACCENT = "#38E8FF"   # 量子电光青（共用电子对 / 成键）
MAGENTA = "#FF4D8D"  # 负相位品红（p 轨道下瓣）
GOLD = "#FFD166"      # 光子金（原子核 / 价电子）
STEEL = "#4E627A"     # 冷灰蓝（结构线 / 电子壳环）
DIM = "#8FA3B8"       # 标签灰

# ─────────────────── Lewis 八隅体几何常量 ───────────────────
SHELL_R = 0.60          # 电子壳（八隅体环）半径（场景单位）
SHELL_SLOTS = (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5)
BOND_DOT_OFF = 0.125    # 共用电子对相对键轴中点的法向偏移
ROW_Y = 0.30            # 主舞台基线 y
HERO_Y = 0.30
HERO_SHELL = 0.78       # 主角 H2O 的电子壳半径（比结构式更大，突出"英雄镜头")
HERO_DOT_OFF = 0.163    # 主角共用电子对法向偏移
CELL_SCALE = 0.90       # Lewis 结构式单元缩放
HERO_TO_CELL = (SHELL_R * CELL_SCALE) / 0.78   # 主角 H2O 迁入结构式行时的等比缩放

# 主族元素价电子排布：孤对电子（成对排布）+ 未成对电子
VALENCE = {
    "H": {"pairs": (), "singles": (0.0,), "duet": (0.0, 180.0)},
    "C": {"pairs": (), "singles": (22.5, 112.5, 202.5, 292.5)},
    "N": {"pairs": ((67.5, 112.5),), "singles": (22.5, 202.5, 292.5)},
    "O": {"pairs": ((67.5, 112.5), (247.5, 292.5)), "singles": (157.5, 22.5)},
}

# Lewis 结构式（原子相对坐标 / 孤对电子角度 / 键：起止原子 + 键级）
LEWIS_SPECS = {
    "H2O": {
        "atoms": [
            ("O", (0.0, 0.0), ((67.5, 112.5), (247.5, 292.5))),
            ("H", (-1.2, 0.0), ()),
            ("H", (1.2, 0.0), ()),
        ],
        "bonds": [(0, 1, 1), (0, 2, 1)],
    },
    "CO2": {
        "atoms": [
            ("O", (-1.2, 0.0), ((67.5, 112.5), (247.5, 292.5))),
            ("C", (0.0, 0.0), ()),
            ("O", (1.2, 0.0), ((67.5, 112.5), (247.5, 292.5))),
        ],
        "bonds": [(0, 1, 2), (1, 2, 2)],
    },
    "NH3": {
        "atoms": [
            ("N", (0.0, 0.0), ((247.5, 292.5),)),
            ("H", (0.0, 1.2), ()),
            ("H", (-1.039, -0.6), ()),
            ("H", (1.039, -0.6), ()),
        ],
        "bonds": [(0, 1, 1), (0, 2, 1), (0, 3, 1)],
    },
}


def smoothstep(t: float) -> float:
    t = float(np.clip(t, 0.0, 1.0))
    return t * t * (3.0 - 2.0 * t)


def polar(center, angle_deg: float, radius: float) -> np.ndarray:
    """极坐标 → 场景坐标。"""
    a = math.radians(angle_deg)
    return np.asarray(center, dtype=float) + radius * np.array(
        [math.cos(a), math.sin(a), 0.0]
    )


def build_atom(
    symbol: str,
    center,
    info: dict,
    shell_r: float = SHELL_R,
    e_radius: float = 0.055,
    nucleus_r: float = 0.095,
    ring_color: str = STEEL,
    ring_opacity: float = 0.30,
    electron_color: str = GOLD,
    show_slots: bool = False,
    label_size: int = 19,
    label_dy: float = 0.33,
):
    """构造一个 Lewis 原子：原子核 + 电子壳环 + 价电子点（+ 元素符号）。

    返回 dict：group / nucleus / ring / electrons（角度 → 发光点）/ label / slots
    """
    center = np.asarray(center, dtype=float)
    nucleus = make_glow_dot(center, radius=nucleus_r, color=GOLD)
    ring = Circle(radius=shell_r, color=ring_color, stroke_width=1.3)
    ring.set_fill(opacity=0.0).set_stroke(opacity=ring_opacity)
    ring.move_to(center)

    electrons = {}
    for ang in info.get("singles", ()):
        electrons[ang] = make_glow_dot(
            polar(center, ang, shell_r), radius=e_radius, color=electron_color
        )
    for pair in info.get("pairs", ()):
        for ang in pair:
            electrons[ang] = make_glow_dot(
                polar(center, ang, shell_r), radius=e_radius, color=electron_color
            )

    used = set(electrons.keys())
    if symbol == "H":
        empty_slots = [a for a in info.get("duet", (0.0, 180.0)) if a not in used]
    else:
        empty_slots = [a for a in SHELL_SLOTS if a not in used]

    label = en_text(symbol, font_size=label_size, color=TEXT_MAIN)
    label.move_to(center + np.array([0.0, label_dy, 0.0]))

    group = VGroup(nucleus, ring, label, *list(electrons.values()))
    slots = VGroup()
    if show_slots:
        for a in empty_slots:
            dot = Circle(radius=0.025, color=DIM, fill_opacity=0.0, stroke_width=0.0)
            dot.move_to(polar(center, a, shell_r))
            dot.set_fill(DIM, opacity=0.55).set_stroke(width=0.0)
            slots.add(dot)
        group.add(slots)

    return {
        "group": group,
        "nucleus": nucleus,
        "ring": ring,
        "electrons": electrons,
        "label": label,
        "slots": slots,
    }


def build_lewis_cell(spec: dict, center, scale: float = 1.0):
    """构造一个 Lewis 结构式（孤对电子＝点，共用电子对＝点对，键＝短线）。"""
    center = np.asarray(center, dtype=float)
    shell_r = SHELL_R * scale
    e_radius = 0.055 * scale
    nucleus_r = 0.095 * scale

    atoms = []
    positions = []
    group = VGroup()
    for symbol, pos, lone_pairs in spec["atoms"]:
        p = center + scale * np.array([pos[0], pos[1], 0.0], dtype=float)
        positions.append(p)
        atom = build_atom(
            symbol,
            p,
            {"pairs": tuple(lone_pairs), "singles": ()},
            shell_r=shell_r,
            e_radius=e_radius,
            nucleus_r=nucleus_r,
            ring_color=ACCENT,
            ring_opacity=0.60,
            label_size=max(11, int(round(19 * scale))),
        )
        atoms.append(atom)
        group.add(atom["group"])

    bond_dots = VGroup()
    bond_lines = VGroup()
    for i, j, order in spec["bonds"]:
        pa, pb = positions[i], positions[j]
        mid = 0.5 * (pa + pb)
        d = pb - pa
        length = float(np.linalg.norm(d))
        if length < 1e-9:
            continue
        u = d / length
        perp = np.array([-u[1], u[0], 0.0])
        line = Line(pa, pb, stroke_width=2.0 * scale, color=STEEL).set_stroke(opacity=0.7)
        bond_lines.add(line)
        offs = (
            [(0.0, 1.0), (0.0, -1.0)]
            if order == 1
            else [(0.0, 1.0), (0.0, -1.0), (1.0, 1.0), (1.0, -1.0)]
        )
        for along, side in offs:
            p = mid + perp * (side * BOND_DOT_OFF * scale) + u * (along * 0.075 * scale)
            bond_dots.add(make_glow_dot(p, radius=e_radius, color=ACCENT))

    group.add(bond_lines)
    group.add(bond_dots)
    return {
        "group": group,
        "atoms": atoms,
        "bond_dots": bond_dots,
        "bond_lines": bond_lines,
    }


def p_orbital_lobe(tau: float = 0.5, n_theta: int = 121):
    """真实 2p 轨道（n=2,l=1,m=0）等值面轮廓（垂直于轨道轴的截面）。

    |psi| = tau·|psi|_max 的外层解 r(θ)，θ 为与轨道轴的夹角；
    全部由 physics.hydrogen_psi 数值求解，返回 (theta[N], r[N])（原子单位 a0）。
    """
    probe = np.linspace(0.0, 14.0, 701)
    zeros = np.zeros_like(probe)
    vals = np.abs(
        physics.hydrogen_psi(2, 1, 0, np.stack([zeros, zeros, probe], axis=-1))
    )
    psi_max = float(vals.max())

    theta = np.linspace(-math.pi / 2, math.pi / 2, n_theta)
    r_out = np.zeros(n_theta)
    for idx, th in enumerate(theta):
        ct = abs(math.cos(th))
        if ct < 1e-9:
            continue
        target = tau * psi_max

        def f(r):
            xyz = np.array([[r * math.sin(th), 0.0, r * math.cos(th)]])
            return abs(float(physics.hydrogen_psi(2, 1, 0, xyz)[0]))

        if f(2.0) < target:
            r_out[idx] = 0.0          # 该方向上等值面不存在（贴住节点面）
            continue
        lo, hi = 2.0, 40.0
        for _ in range(64):
            mid = 0.5 * (lo + hi)
            if f(mid) > target:
                lo = mid
            else:
                hi = mid
        r_out[idx] = 0.5 * (lo + hi)
    return theta, r_out


def p_lobe_polygon(tau: float = 0.5, length: float = 1.45, sign: int = 1):
    """用真实等值面轮廓生成一个 p 轨道瓣（填充多边形）。

    length = 轨道瓣尖端到原子核的距离（场景单位），据此换算比例尺。
    """
    theta, r_out = p_orbital_lobe(tau=tau)
    tip = float(np.max(r_out))
    scale = length / max(tip, 1e-6)
    pts = [np.zeros(3)]
    for th, r in zip(theta, r_out):
        if r <= 0.0:
            continue
        x = r * math.sin(th)
        z = sign * r * math.cos(th)
        pts.append(np.array([x * scale, z * scale, 0.0]))
    return Polygon(
        *pts,
        color=ACCENT if sign > 0 else MAGENTA,
        fill_opacity=0.24,
        stroke_width=2.0,
    )


# ─────────────────── V3：右上角历史锚点 / 金句窄条 ───────────────────
#  V3 时间轴已移到底栏，右上角 y∈[2.50, 2.95] 空出来；
#  这里把 vfx.history_card / quote_card 的纵向大卡压扁成横向窄条（宽 ≤ 3.2、高 ≤ 0.42），
#  贴在 x≈[3.35, 6.55] 的顶部横带里，既不压 MO 读数栏，也不压 HYB 的 sp³ 栏。
def history_strip(
    year: str,
    name_zh: str,
    name_en: str,
    life: str,
    place_zh: str,
    era: str = "III",
    max_w: float = 3.2,
    max_h: float = 0.30,
    right: float = 6.55,
    y: float = 2.68,
) -> VGroup:
    """历史锚点横向窄条：巨大年份 + 姓名 + 生卒 + 地点，压成一行贴右上角。"""
    card = vfx.history_card(year, name_zh, name_en, life, place_zh, era=era)
    strip = VGroup(card[0], card[2], card[3]).arrange(RIGHT, buff=0.26, aligned_edge=DOWN)
    s = min(max_h / max(strip.height, 1e-6), max_w / max(strip.width, 1e-6))
    strip.scale(s)
    strip.move_to([right, y, 0.0], aligned_edge=RIGHT)
    strip.set_z_index(35)
    return strip


def quote_strip(
    zh: str,
    en: str = "",
    color: str = TEXT_MAIN,
    max_w: float = 3.2,
    max_h: float = 0.42,
    right: float = 2.30,
    y: float = 2.70,
) -> VGroup:
    """金句卡：压扁后贴在顶部横带（与历史条左右错开）。"""
    card = vfx.quote_card(zh, en, color=color)
    s = min(max_h / max(card.height, 1e-6), max_w / max(card.width, 1e-6))
    card.scale(s)
    card.move_to([right, y, 0.0], aligned_edge=RIGHT)
    card.set_z_index(35)
    return card


# ═════════════════════════ 9A · LewisOctet（2D） ═════════════════════════
class LewisOctet(Scene):
    """1916 · Lewis：价电子 → 共用电子对 → Lewis 结构式 → 八隅体规则。"""

    def construct(self) -> None:
        apply_era(self, "III")
        plaque, bar = build_hud(
            9,
            "1916 · 电子对与八隅体规则",
            "Lewis Electron-Pair Bonding",
            "III",
        )
        self.live = VGroup()          # 当前在场、需要一起淡出的对象
        open_from_black(
            self, FadeIn(plaque, shift=DOWN * 0.12), FadeIn(bar), run_time=0.8
        )

        # ── V3 篇章卡：下篇 · 编织化学键（随后收进左上标牌）──
        chap = vfx.chapter_card("下篇", "编织化学键", "1916 — 1931", era="III")
        chap.move_to([0.0, 0.10, 0.0])
        cue(self, "riser")
        self.play(FadeIn(chap, shift=UP * 0.16), run_time=0.55)
        self.wait(1.05)
        self.play(
            chap.animate.scale(0.16).move_to([-5.05, 3.42, 0.0]).set_opacity(0.0),
            run_time=0.6,
        )
        self.remove(chap)

        self._valence_row()
        self._bonding()
        self._lewis_row()

        print("SAFE:", safe_report(plaque, bar, *self.live))
        # V3：FadeOut 在 clean_up_from_scene 会把样式复原（可能瞬间"弹回"），
        #      统一改用 fade_to_invisible + remove，杜绝重影。
        close_to_black(self, *fade_to_invisible(plaque, bar, *self.live), run_time=0.9)
        self.remove(plaque, bar, *self.live)

    # ───────── Beat 1：孤立原子的价电子与空槽位 ─────────
    def _valence_row(self):
        row = VGroup()
        counters = VGroup()
        atoms = []
        vals = []
        for symbol, x in zip(("H", "C", "N", "O"), (-4.85, -1.62, 1.62, 4.85)):
            atom = build_atom(
                symbol,
                np.array([x, ROW_Y, 0.0]),
                VALENCE[symbol],
                shell_r=0.66,
                e_radius=0.060,
                nucleus_r=0.104,
                label_dy=0.36,
                show_slots=True,
            )
            n_val = 2 * len(VALENCE[symbol]["pairs"]) + len(VALENCE[symbol]["singles"])
            vals.append(n_val)
            atoms.append(atom)
            row.add(atom["group"])
            # V3：价电子计数改成可滚动数值（DecimalNumber），出场后滚到真值
            count = vfx.make_counter(0, decimals=0, font_size=15, color=DIM)
            count.move_to(np.array([x, ROW_Y - 1.04, 0.0]))
            counters.add(count)

        self.play(
            LaggedStart(*[FadeIn(a["group"]) for a in atoms], lag_ratio=0.20),
            LaggedStart(*[FadeIn(c) for c in counters], lag_ratio=0.20),
            run_time=1.6,
        )
        # V3：价电子计数滚动（H 1 / C 4 / N 5 / O 6）
        self.play(
            *[
                vfx.roll_counter(c, 0, n, run_time=0.9, scene=self, sound="tick")
                for c, n in zip(counters, vals)
            ],
            run_time=0.9,
        )
        self.wait(0.6)
        self.play(FadeOut(row), FadeOut(counters), run_time=0.9, rate_func=EASE)

    # ───────── Beat 2：共用电子对的形成 ─────────
    def _bonding(self):
        center = np.array([0.0, HERO_Y, 0.0])
        hero_label = int(round(19 * CELL_SCALE / HERO_TO_CELL))   # 缩放后与结构式单元字号一致
        o = build_atom("O", center, VALENCE["O"], shell_r=HERO_SHELL,
                       e_radius=0.072, nucleus_r=0.124, label_dy=0.43,
                       label_size=hero_label)
        hl = build_atom("H", np.array([-3.00, HERO_Y, 0.0]),
                        {"pairs": (), "singles": (180.0,)}, shell_r=HERO_SHELL,
                        e_radius=0.072, nucleus_r=0.124, label_dy=0.43,
                        label_size=hero_label)
        hr = build_atom("H", np.array([3.00, HERO_Y, 0.0]),
                        {"pairs": (), "singles": (0.0,)}, shell_r=HERO_SHELL,
                        e_radius=0.072, nucleus_r=0.124, label_dy=0.43,
                        label_size=hero_label)

        self.hero = VGroup(o["group"], hl["group"], hr["group"])
        self.play(
            FadeIn(o["group"]),
            FadeIn(hl["group"]),
            FadeIn(hr["group"]),
            run_time=1.0,
            rate_func=EASE,
        )
        self.wait(0.8)

        # 两个 H 靠拢（壳层相切于 ±0.5）
        self.play(
            hl["group"].animate.move_to(np.array([-1.56, HERO_Y, 0.0])),
            hr["group"].animate.move_to(np.array([1.56, HERO_Y, 0.0])),
            run_time=2.2,
            rate_func=EASE,
        )

        # 电子奔向中点：O 的两个未成对电子 + 两个 H 的价电子 → 共用电子对
        o_left = o["electrons"][157.5]
        o_right = o["electrons"][22.5]
        h_left = hl["electrons"][180.0]
        h_right = hr["electrons"][0.0]
        mid_l = np.array([-0.78, HERO_Y, 0.0])
        mid_r = np.array([0.78, HERO_Y, 0.0])
        off = np.array([0.0, HERO_DOT_OFF, 0.0])

        self.play(
            o_left.animate.move_to(mid_l + off).set_color(ACCENT),
            h_left.animate.move_to(mid_l - off).set_color(ACCENT),
            o_right.animate.move_to(mid_r + off).set_color(ACCENT),
            h_right.animate.move_to(mid_r - off).set_color(ACCENT),
            run_time=1.6,
            rate_func=EASE,
        )

        # 键线 + 八隅体点亮（成键后 O 周围 8 个电子、H 周围 2 个）
        lines = VGroup(
            Line([0.0, HERO_Y, 0.0], [-1.56, HERO_Y, 0.0], stroke_width=2.4, color=STEEL)
            .set_stroke(opacity=0.8),
            Line([0.0, HERO_Y, 0.0], [1.56, HERO_Y, 0.0], stroke_width=2.4, color=STEEL)
            .set_stroke(opacity=0.8),
        )
        rings = [o["ring"], hl["ring"], hr["ring"]]
        # V3：八隅体点亮 —— 同步脉冲波纹（O 核心向外扩散）
        cue(self, "ping")
        self.play(
            Create(lines),
            *[r.animate.set_stroke(opacity=0.60).set_color(ACCENT) for r in rings],
            vfx.pulse_rings(
                point=np.array([0.0, HERO_Y, 0.0]),
                color=ACCENT,
                n=3,
                r1=1.55,
                run_time=1.0,
            ),
            run_time=1.0,
        )

        self.ins_pair = inscription(r"\text{shared pair} = \text{covalent bond}", font_size=27)
        self.play(FadeIn(self.ins_pair), run_time=1.2, rate_func=EASE)
        self.wait(1.4)
        self.play(FadeOut(self.ins_pair), run_time=1.0)
        self.hero.add(lines)
        self.live.add(self.hero)

    # ───────── Beat 3：Lewis 结构式三联 + 八隅体铭文 ─────────
    def _lewis_row(self):
        x_positions = {"H2O": -3.95, "CO2": 0.0, "NH3": 3.95}
        # V3 尺度穿刺：英雄镜头复制体在 0.7s 内冲向镜头并消失（快闪，避免留下重影），
        #              原体同时等比迁入结构式左格（几何完全一致，无形变）
        zoom_copy = self.hero.copy()
        self.add(zoom_copy)
        cue(self, "whoosh")
        self.play(
            self.hero.animate(run_time=1.8)
            .scale(HERO_TO_CELL)
            .move_to(np.array([x_positions["H2O"], ROW_Y, 0.0])),
            AnimationGroup(
                zoom_copy.animate.scale(2.6).set_opacity(0.0),
                run_time=0.7,
            ),
            vfx.flash(self, peak=0.42),
        )
        self.remove(zoom_copy)

        cells = {}
        for key in ("CO2", "NH3"):
            cells[key] = build_lewis_cell(
                LEWIS_SPECS[key], np.array([x_positions[key], ROW_Y, 0.0]), CELL_SCALE
            )
        self.play(FadeIn(cells["CO2"]["group"]), run_time=1.2, rate_func=EASE)
        self.play(FadeIn(cells["NH3"]["group"]), run_time=1.2, rate_func=EASE)

        formulas = VGroup()
        for key, x in x_positions.items():
            f = chem(r"\ce{%s}" % key, font_size=26, color=FORMULA_COLOR)
            f.move_to(np.array([x, -1.15, 0.0]))
            formulas.add(f)
        self.play(
            LaggedStart(*[FadeIn(f) for f in formulas], lag_ratio=0.30),
            run_time=1.6,   # 自然错峰 = 1.0 + 0.3 + 0.3（原来 1.2 会把后两项截断后跳满）
        )
        self.wait(1.4)

        self.ins_octet = inscription(
            r"\text{Octet rule}\;:\;8\,\text{ valence } e^-\;(\text{H}: 2)"
        )
        self.play(FadeIn(self.ins_octet), run_time=1.2, rate_func=EASE)

        # V3 历史锚点：替换原 2.2s 静止（右上角横向窄条，不压铭文与结构式）
        card = history_strip(
            "1916", "路易斯", "G. N. Lewis", "1875 – 1946", "伯克利", era="III"
        )
        cue(self, "chime")
        self.play(FadeIn(card, shift=LEFT * 0.25), run_time=0.55)
        self.wait(1.15)
        self.play(FadeOut(card, shift=RIGHT * 0.15), run_time=0.45)
        self.remove(card)

        self.live.add(cells["CO2"]["group"], cells["NH3"]["group"], formulas, self.ins_octet)


# ═════════════════════════ 9B · ValenceBond（2D） ═════════════════════════
class ValenceBond(Scene):
    """1927 · 价键理论：自旋相反的电子配对 → σ 头碰头 → π 肩并肩 → C=C = σ + π。"""

    FIELD_X = (-3.25, 3.25)
    FIELD_Y = (-1.95, 1.95)
    ANG_PER_UNIT = 0.85
    R_FAR = 3.40
    R_E = float(physics.H2_MORSE["Re"])   # 0.74 Å
    PI_X = 0.66                            # π 键两个原子的 x 间距（场景单位）
    LOBE_LEN = 1.70                        # p 轨道瓣尖端到核的距离

    def construct(self) -> None:
        apply_era(self, "III")
        plaque, bar = build_hud(
            10,
            "1927 · 价键理论",
            "Valence Bond Theory · σ and π Bonds",
            "III",
        )
        self.live = VGroup()
        self.plaque, self.bar = plaque, bar   # 供 zoom_through 排除 HUD
        open_from_black(
            self, FadeIn(plaque, shift=DOWN * 0.12), FadeIn(bar), run_time=0.8
        )

        self._h2_pairing()
        self._sigma_bond()
        self._pi_bond()
        self._double_bond()

        print("SAFE:", safe_report(plaque, bar, *self.live))
        # V3：FadeOut 会复原样式（可能瞬间"弹回"）→ 改用 fade_to_invisible + remove
        close_to_black(self, *fade_to_invisible(plaque, bar, *self.live), run_time=0.9)
        self.remove(plaque, bar, *self.live)

    # ───────── Beat 1：两个 1s 靠近 ─────────
    def _h2_pairing(self):
        self.R = ValueTracker(self.R_FAR)
        cx = 0.5 * (self.FIELD_X[0] + self.FIELD_X[1])
        cy = 0.5 * (self.FIELD_Y[0] + self.FIELD_Y[1])

        def density_fn(X, Y):
            Xa = (X - cx) / self.ANG_PER_UNIT
            Ya = (Y - cy) / self.ANG_PER_UNIT
            R = float(self.R.get_value())
            w = smoothstep((2.60 - R) / (2.60 - 1.60))
            atomic = physics.h2_atomic_density(Xa, Ya, R)
            bonding = physics.h2_density(Xa, Ya, R, sign=1)
            return (1.0 - w) * atomic + w * bonding

        self.field = DensityField(
            density_fn,
            x_range=self.FIELD_X,
            y_range=self.FIELD_Y,
            grid_w=q(170, 340),
            grid_h=q(150, 300),
            color=ACCENT,
            gamma=0.55,
            edge_fade=0.24,
        )
        self.field.add_updater(lambda m: m.refresh())

        self.nuclei = VGroup(
            make_glow_dot([-1.4, cy, 0.0], radius=0.085, color=GOLD),
            make_glow_dot([1.4, cy, 0.0], radius=0.085, color=GOLD),
        )

        def nuclei_updater(m, dt):
            dx = 0.5 * float(self.R.get_value()) * self.ANG_PER_UNIT
            m[0].move_to([cx - dx, cy, 0.0])
            m[1].move_to([cx + dx, cy, 0.0])

        self.nuclei.add_updater(nuclei_updater)

        self.e_left = make_glow_dot([-2.0, cy, 0.0], radius=0.055, color=ACCENT)
        self.e_right = make_glow_dot([2.0, cy, 0.0], radius=0.055, color=ACCENT)
        self.spin_l = MathTex(r"\uparrow", font_size=20, color=GOLD)
        self.spin_r = MathTex(r"\uparrow", font_size=20, color=GOLD)
        self.spin_l.move_to([-2.0, cy + 0.44, 0.0])
        self.spin_r.move_to([2.0, cy + 0.44, 0.0])

        def electron_updater(m, dt):
            dx = 0.5 * float(self.R.get_value()) * self.ANG_PER_UNIT
            self.e_left.move_to([cx - dx - 0.60, cy, 0.0])
            self.e_right.move_to([cx + dx + 0.60, cy, 0.0])
            self.spin_l.move_to([cx - dx - 0.60, cy + 0.44, 0.0])
            self.spin_r.move_to([cx + dx + 0.60, cy + 0.44, 0.0])

        self.e_left.add_updater(electron_updater)
        self.e_right.add_updater(electron_updater)

        self.play(FadeIn(self.field), FadeIn(self.nuclei), run_time=1.0, rate_func=EASE)
        self.play(
            FadeIn(self.e_left), FadeIn(self.e_right),
            FadeIn(self.spin_l), FadeIn(self.spin_r),
            run_time=1.0, rate_func=EASE,
        )
        self.wait(0.7)

        self.play(self.R.animate.set_value(self.R_E), run_time=3.0, rate_func=EASE)

    # ───────── Beat 2：σ 键（头碰头）与自旋翻转 ─────────
    def _sigma_bond(self):
        cy = 0.5 * (self.FIELD_Y[0] + self.FIELD_Y[1])
        # 先解除跟随 updater，否则会覆盖电子奔向中点的动画
        self.e_left.clear_updaters()
        self.e_right.clear_updaters()

        # 自旋翻转：平行 → 反平行（Pauli）
        # V3：翻转瞬间加画面抖动 + 脉冲波纹（"平行自旋被拒"的冲击感）
        cue(self, "boom")
        self.play(
            Rotate(self.spin_r, angle=PI),
            vfx.camera_shake(self, amp=0.045, run_time=1.0, seed=3),
            vfx.pulse_rings(
                point=self.spin_r.get_center(),
                color=GOLD,
                n=2,
                r1=1.05,
                run_time=1.0,
            ),
            run_time=1.0,
        )
        self.wait(0.3)

        # 两个电子落入键轴中点 → 共用电子对
        self.play(
            self.e_left.animate.move_to([0.0, cy + BOND_DOT_OFF, 0.0]),
            self.e_right.animate.move_to([0.0, cy - BOND_DOT_OFF, 0.0]),
            self.spin_l.animate.move_to([-0.26, cy + 0.56, 0.0]),
            self.spin_r.animate.move_to([0.26, cy + 0.56, 0.0]),
            run_time=1.4,
            rate_func=EASE,
        )

        self.bond_glow = make_glow_dot([0.0, cy, 0.0], radius=0.16, color=ACCENT)
        self.sigma_label = MathTex(r"\sigma", font_size=30, color=ACCENT)
        self.sigma_label.move_to([0.0, cy - 1.15, 0.0])
        self.head_arrows = VGroup(
            Arrow([-1.30, cy - 0.55, 0.0], [-0.44, cy - 0.55, 0.0],
                  buff=0.0, stroke_width=2.4, color=DIM,
                  max_tip_length_to_length_ratio=0.22),
            Arrow([1.30, cy - 0.55, 0.0], [0.44, cy - 0.55, 0.0],
                  buff=0.0, stroke_width=2.4, color=DIM,
                  max_tip_length_to_length_ratio=0.22),
        )
        self.play(
            FadeIn(self.bond_glow), FadeIn(self.sigma_label), FadeIn(self.head_arrows),
            run_time=1.0, rate_func=EASE,
        )

        # V3 局部放大镜：把键轴中点的共用电子对放大成画中画
        self.lens = vfx.make_lens(
            source=VGroup(self.e_left, self.e_right),
            center=[-2.45, -1.15, 0.0],
            radius=0.85,
            scale=3.0,
            color=ACCENT,
        )
        cue(self, "ping")
        self.play(FadeIn(self.lens), run_time=0.6)
        self.wait(0.5)

        self.ins_vb = inscription(
            r"\uparrow\!\downarrow\;\text{ max. overlap }\Rightarrow\text{ covalent bond}",
            font_size=25,
        )
        self.play(FadeIn(self.ins_vb), run_time=1.2, rate_func=EASE)

        # V3 历史锚点：替换原 2.0s 静止（右上角横向窄条）
        card = history_strip(
            "1927", "海特勒 · 伦敦", "Heitler & London", "1927", "苏黎世", era="III"
        )
        cue(self, "chime")
        self.play(FadeIn(card, shift=LEFT * 0.25), run_time=0.55)
        self.wait(1.15)
        self.play(FadeOut(card, shift=RIGHT * 0.15), run_time=0.45)
        self.remove(card)

        self.play(FadeOut(self.ins_vb), run_time=1.0)

        self.h2_group = Group(   # DensityField 是 ImageMobject，混合分组必须用 Group
            self.field, self.nuclei, self.e_left, self.e_right,
            self.spin_l, self.spin_r, self.bond_glow, self.sigma_label,
            self.head_arrows,
        )
        self.field.clear_updaters()
        self.nuclei.clear_updaters()
        self.e_left.clear_updaters()
        self.e_right.clear_updaters()
        # V3 尺度穿刺：σ 视图整体冲向镜头（顺接下一段 π 键；whoosh 由 zoom_through 登记）
        self.play(
            *vfx.zoom_through(
                self,
                factor=2.4,
                center=[0.0, 0.0, 0.0],
                run_time=0.9,
                peak=0.55,
                exclude=(self.plaque, self.bar, self.lens),
            ),
            run_time=0.9,
        )
        self.play(
            FadeOut(self.h2_group), FadeOut(self.lens), run_time=0.5, rate_func=EASE
        )

    # ───────── Beat 3：π 键（p 轨道肩并肩） ─────────
    def _pi_bond(self):
        up = p_lobe_polygon(tau=0.5, length=self.LOBE_LEN, sign=1)
        down = p_lobe_polygon(tau=0.5, length=self.LOBE_LEN, sign=-1)

        self.pi_left = VGroup(up.copy(), down.copy()).move_to(
            np.array([-1.55, 0.0, 0.0])
        )
        self.pi_right = VGroup(up.copy(), down.copy()).move_to(
            np.array([1.55, 0.0, 0.0])
        )
        self.play(FadeIn(self.pi_left), FadeIn(self.pi_right), run_time=1.2, rate_func=EASE)
        self.wait(0.7)

        self.play(
            self.pi_left.animate.move_to(np.array([-self.PI_X, 0.0, 0.0])),
            self.pi_right.animate.move_to(np.array([self.PI_X, 0.0, 0.0])),
            run_time=1.5, rate_func=EASE,
        )

        # 肩并肩重叠区（上下各一处）
        self.overlap = VGroup(
            make_glow_dot([0.0, 0.88, 0.0], radius=0.24, color=ACCENT),
            make_glow_dot([0.0, -0.88, 0.0], radius=0.24, color=MAGENTA),
        )
        self.pi_label = MathTex(r"\pi", font_size=30, color=FORMULA_COLOR)
        self.pi_label.move_to([0.0, 2.16, 0.0])
        self.pi_arrow = Arrow(
            [0.0, 1.94, 0.0], [0.0, 1.44, 0.0], buff=0.0, stroke_width=2.0,
            color=DIM, max_tip_length_to_length_ratio=0.16,
        )
        self.play(
            FadeIn(self.overlap), FadeIn(self.pi_label), FadeIn(self.pi_arrow),
            run_time=1.2, rate_func=EASE,
        )
        self.wait(1.3)

    # ───────── Beat 4：双键 = σ + π ─────────
    def _double_bond(self):
        self.c_labels = VGroup(
            en_text("C", font_size=18, color=TEXT_MAIN).move_to([-self.PI_X - 0.26, 0.0, 0.0]),
            en_text("C", font_size=18, color=TEXT_MAIN).move_to([self.PI_X + 0.26, 0.0, 0.0]),
        )
        self.sigma_bar = Line(
            [-self.PI_X, 0.0, 0.0], [self.PI_X, 0.0, 0.0], stroke_width=5.0, color=ACCENT
        ).set_stroke(opacity=0.85)
        self.sigma_pair = VGroup(
            make_glow_dot([0.0, 0.12, 0.0], radius=0.055, color=ACCENT),
            make_glow_dot([0.0, -0.12, 0.0], radius=0.055, color=ACCENT),
        )

        self.play(
            FadeIn(self.c_labels), Create(self.sigma_bar),
            FadeIn(self.sigma_pair),
            run_time=1.2, rate_func=EASE,
        )

        self.ins_double = chem_inscription(r"\ce{C=C} \;=\; \sigma + \pi", font_size=30)
        self.play(FadeIn(self.ins_double), run_time=1.2, rate_func=EASE)
        self.wait(2.4)

        self.live.add(
            self.pi_left, self.pi_right, self.overlap, self.pi_label, self.pi_arrow,
            self.c_labels, self.sigma_bar, self.sigma_pair,
            self.ins_double,
        )


# ─────────────────────── 模块自检入口 ───────────────────────
if __name__ == "__main__":
    theta, r_out = p_orbital_lobe(tau=0.5)
    print("p lobe tip (a0):", round(float(r_out[0]), 3),
          " max theta(deg):", round(float(np.degrees(theta[-1])), 1))
    print("valence:", {k: 2 * len(v["pairs"]) + len(v["singles"]) for k, v in VALENCE.items()})
    print("R_e:", ValenceBond.R_E, " ANG:", ValenceBond.ANG_PER_UNIT)
