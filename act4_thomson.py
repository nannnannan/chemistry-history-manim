# -*- coding: utf-8 -*-
"""
act4_thomson.py — Act 4 · 劈开“不可分”：电子与葡萄干布丁（1897 · J. J. Thomson）

子画面 A：阴极射线在匀强电场中的真实抛物线偏转
          y = (eE / 2 m v^2) x^2 —— x、y、v、E、m、e 全部取真实物理量，
          numpy 逐点计算；入射直线为水平直线，离开电场后沿出口切线直线飞行打到荧光屏。
子画面 B：从实心原子球中依次剥离出第一批带负电的电子 e^-。
子画面 C：实心球半透明化为柔和正电介质球，内部镶嵌微振电子 —— 葡萄干布丁模型。

────────────────────────────────────────────────────────────────────────────
Soundtrack Cue（配乐情绪与节拍建议）
────────────────────────────────────────────────────────────────────────────
· 器乐音色：低音大提琴持续长音 + 玻璃质高频铃音（颗粒感很轻）+ 极克制的电子脉冲底噪；
  全幕无鼓点，仅在段落切换处用一记柔和低鼓轻点。
· 情绪弧线：
  1) 0–15s「仪器感」：冷静、精密、实验室白噪底噪，节拍稳定如仪器读数，
     弦乐保持单音长音不铺旋律，把注意力留给抛物线本身。
  2) 15–29s「发现感」：弦乐上行一个小三度，每剥出一颗电子落一记铃音，
     情绪由冷静转为带一点惊讶的雀跃，但依旧克制。
  3) 29–45s「模型感」：暖弦持续音 + 低音铺底，布丁模型成立时情绪转为柔和笃定。
  4) 45–50s「留白」：只留一层持续音与极缓的弦乐泛音，让布丁原子独处呼吸，
     为 Act 5 的“空旷”做情绪上的预降。
· 高潮卡点预估：电子首次剥离 ≈ 19.5s；布丁模型成型 ≈ 33.0s（Act 5 的静默高点由此蓄势）。
· 建议总长 48–52s，结尾留 1.2s 纯静默后切黑，与下一幕无缝衔接。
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
    UP,
    Arrow,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    MoveAlongPath,
    Rectangle,
    Scene,
    VGroup,
    ValueTracker,
    VMobject,
    linear,
)

from common import (
    EASE,
    TEXT_MAIN,
    TEXT_SUB,
    apply_era,
    build_hud,
    chem_inscription,
    clear_updaters_recursive,
    close_to_black,
    cue,
    en_text,
    formula,
    inscription,
    make_dashed_circle,
    make_glow_dot,
    make_soft_blob,
    open_from_black,
    q,
    safe_report,
)
from vfx import (
    PURE_WHITE,
    STAMP_RED,
    camera_shake,
    debris,
    flash,
    history_card,
    card_in,
    make_shards_disc,
    make_stamp,
    pulse_rings,
    shatter,
    stamp_slam,
    zoom_through,
)

# ───────────────────────────── 调色 ─────────────────────────────
BEAM = "#5BC0BE"        # 阴极射线 / 电子（元素青）
BEAM_HOT = "#9FF2F0"    # 射线头部高光
LAB = "#4FA3D1"         # 实验室钢蓝（极板、电场线）
POSITIVE = "#E5A93C"    # 黄铜金（正电介质）
ATOM_FILL = "#22384F"   # 实心球填充
ATOM_EDGE = "#C7D6E8"   # 精密冷银



class ThomsonElectron(Scene):
    """Act 4 · 劈开“不可分”：电子与葡萄干布丁（1897）。"""

    def construct(self) -> None:
        apply_era(self, "II")
        plaque, bar = build_hud(4, "1897 · 劈开不可分：电子", "Thomson & the Electron", "II")
        # HUD 句柄：尺度穿刺时排除标牌与底栏
        self._hud = (plaque, bar)

        open_from_black(
            self,
            FadeIn(plaque, shift=DOWN * 0.12),
            FadeIn(bar),
            run_time=0.8,
        )

        self.scene_a_deflection()
        self.scene_b_strip()
        self.scene_c_pudding()

        close_to_black(self, FadeOut(plaque), FadeOut(bar), run_time=0.9)

    # ───────────────────── 子画面 A：阴极射线抛物线偏转 ─────────────────────
    def scene_a_deflection(self) -> None:
        # ── 真实物理参数（SI）──────────────────────────────────────────
        E_FIELD = 400.0               # 匀强电场强度 (V/m)：由下“+”板指向上“-”板
        V_RAY = 1.0e7                 # 电子速率 (m/s)
        M_E = 9.1093837015e-31        # 电子质量 (kg)
        Q_E = 1.602176634e-19         # 元电荷 (C)
        PLATE_X0, PLATE_X1 = -0.28, 0.28   # 电场区（极板）左右边界 (m)
        X_SOURCE, X_SCREEN = -0.984, 0.984  # 电子枪 / 荧光屏位置 (m)
        SCALE = 6.2                   # 画面单位 / m
        Y0 = 0.95                     # 射线入射高度（画面单位）

        # 抛物线系数 y = (eE / 2 m v^2) x^2：电场由下正板指向上负板（向上），
        # 电子带负电，受力 F = -eE 与电场反向，故射线向下偏转
        coeff = Q_E * E_FIELD / (2.0 * M_E * V_RAY**2)   # 1/m

        # ── numpy 逐点计算真实轨迹（米）───────────────────────────────
        x_in = np.linspace(X_SOURCE, PLATE_X0, 80)
        y_in = np.full_like(x_in, Y0 / SCALE)
        x_p = np.linspace(PLATE_X0, PLATE_X1, 260)
        y_p = Y0 / SCALE - coeff * (x_p - PLATE_X0) ** 2
        slope_out = -2.0 * coeff * (PLATE_X1 - PLATE_X0)
        x_o = np.linspace(PLATE_X1, X_SCREEN, 200)
        y_o = (
            Y0 / SCALE
            - coeff * (PLATE_X1 - PLATE_X0) ** 2
            + slope_out * (x_o - PLATE_X1)
        )
        xs = np.concatenate([x_in, x_p, x_o])
        ys = np.concatenate([y_in, y_p, y_o])
        pts = np.column_stack([xs * SCALE, ys * SCALE, np.zeros(xs.size)])

        plate_x0, plate_x1 = PLATE_X0 * SCALE, PLATE_X1 * SCALE
        y_final = float(ys[-1])

        # ── 仪器：极板、电场线、荧光屏、阴极 ─────────────────────────
        plate_w = plate_x1 - plate_x0
        plates = VGroup(
            Rectangle(
                width=plate_w, height=0.10, stroke_width=1.4,
                stroke_color=LAB, fill_color="#0C1A2B", fill_opacity=0.85,
            ).move_to([0.0, 1.95, 0.0]),
            Rectangle(
                width=plate_w, height=0.10, stroke_width=1.4,
                stroke_color=LAB, fill_color="#0C1A2B", fill_opacity=0.85,
            ).move_to([0.0, -1.95, 0.0]),
        )
        sign_top = formula(r"-", font_size=24, color=LAB).move_to([plate_x1 + 0.28, 1.95, 0.0])
        sign_bot = formula(r"+", font_size=24, color=LAB).move_to([plate_x1 + 0.28, -1.95, 0.0])

        field_arrows = VGroup(
            *[
                Arrow(
                    [x, -0.60, 0.0], [x, 0.22, 0.0], buff=0.0,
                    stroke_width=1.8, color=LAB, fill_color=LAB,
                    max_tip_length_to_length_ratio=0.16,
                )
                for x in (-1.40, -0.70, 0.0, 0.70, 1.40)
            ]
        )
        for a in field_arrows:
            a.set_stroke(opacity=0.55)
            a.set_fill(opacity=0.55)

        cathode = Rectangle(
            width=0.16, height=0.90, stroke_width=1.6,
            stroke_color=ATOM_EDGE, fill_color="#0C1A2B", fill_opacity=0.9,
        ).move_to([X_SOURCE * SCALE - 0.16, Y0, 0.0])

        screen = Rectangle(
            width=0.26, height=3.60, stroke_width=1.4,
            stroke_color=ATOM_EDGE, fill_color="#081220", fill_opacity=0.95,
        ).move_to([X_SCREEN * SCALE + 0.13, -0.30, 0.0])
        screen.set_stroke(opacity=0.55)

        # 未偏转参考线（只画电场区右侧，避免与实线射线重叠）
        reference = DashedLine(
            [plate_x1, Y0, 0.0], [X_SCREEN * SCALE, Y0, 0.0],
            stroke_width=1.2, color=LAB, dash_length=0.14, dashed_ratio=0.55,
        )
        reference.set_stroke(opacity=0.42)
        ref_spot = Dot(
            [X_SCREEN * SCALE, Y0, 0.0], radius=0.055, color=ATOM_EDGE,
            fill_opacity=0.38, stroke_width=0,
        )

        beam = VMobject().set_points_as_corners(pts)
        beam.set_stroke(color=BEAM, width=2.6, opacity=0.95)
        head = make_glow_dot(pts[0], radius=0.075, color=BEAM_HOT)
        hit = make_glow_dot(
            [X_SCREEN * SCALE, y_final, 0.0], radius=0.10, color=BEAM_HOT
        )

        ins = inscription(r"y = \tfrac{eE}{2mv^{2}}\,x^{2}", font_size=26)

        # ── 演出 ─────────────────────────────────────────────────────
        self.play(
            FadeIn(plates), FadeIn(sign_top), FadeIn(sign_bot),
            FadeIn(field_arrows), FadeIn(cathode), FadeIn(screen),
            run_time=1.5, rate_func=EASE,
        )
        self.wait(0.8)
        self.play(FadeIn(reference), FadeIn(ref_spot), run_time=0.9, rate_func=EASE)
        self.wait(0.6)
        self.play(
            Create(beam),
            MoveAlongPath(head, beam),
            run_time=3.2, rate_func=linear,
        )
        self.wait(0.4)
        # ── 爆点 1：阴极射线命中荧光屏 ────────────────────────────
        #      flash + 画面抖动 + 朱红印章「原子不可分」+ 脉冲波纹
        #      cue: sub + stamp
        hit_pt = np.array([X_SCREEN * SCALE, y_final, 0.0])
        stamp = make_stamp(
            "原子不可分", "INDIVISIBLE ?", color=STAMP_RED, font_size=28
        )
        stamp.move_to([3.60, 1.90, 0.0])
        cue(self, "sub", dt=0.0)
        self.play(
            FadeIn(hit, scale=0.4),
            FadeIn(ins),
            stamp_slam(self, stamp, run_time=0.50, shake=0.05, rings=False, sound="stamp"),
            pulse_rings(
                point=hit_pt,
                color=STAMP_RED,
                n=3,
                r0=0.12,
                r1=0.50,
                run_time=0.80,
            ),
            flash(self, peak=0.55, run_time=0.50),
            camera_shake(self, amp=0.05, run_time=0.45),
        )
        self.play(
            pulse_rings(
                point=hit_pt,
                color=STAMP_RED,
                n=2,
                r0=0.16,
                r1=0.50,
                run_time=0.90,
            )
        )
        self.wait(1.6)
        self.play(FadeOut(stamp), run_time=0.6, rate_func=EASE)

        # ── 清场 ─────────────────────────────────────────────────────
        self.play(
            FadeOut(beam), FadeOut(head), FadeOut(hit),
            FadeOut(reference), FadeOut(ref_spot), FadeOut(ins),
            FadeOut(plates), FadeOut(sign_top), FadeOut(sign_bot),
            FadeOut(field_arrows), FadeOut(cathode), FadeOut(screen),
            run_time=1.3, rate_func=EASE,
        )


    # ───────────────────── 子画面 B：剥离电子 ─────────────────────
    def scene_b_strip(self) -> None:
        rng = np.random.default_rng(42)
        R_ATOM = 1.45

        # 实心原子：先是光滑的一整块；第一颗电子顶开裂口时，
        # 内部「其实早就是拼起来的」碎片结构才显影，随后真正碎裂。
        ball = Circle(
            radius=R_ATOM, stroke_width=2.4,
            stroke_color=ATOM_EDGE, fill_color=ATOM_FILL, fill_opacity=0.98,
        )
        shards = make_shards_disc(
            center=ORIGIN,
            radius=R_ATOM,
            rings=3,
            sectors=7,
            color=ATOM_EDGE,
            fill_opacity=0.96,
            stroke_width=1.2,
            seed=5,
        )
        for shard in shards:
            shard.set_fill(ATOM_FILL, opacity=0.96)
            # 外圈 7 块保留较亮的边（球壳轮廓），内部 20 块接缝压暗——
            # 否则会看成「飞镖靶」而不是一颗破裂的原子。
            if float(np.linalg.norm(shard.get_center())) > R_ATOM * 0.62:
                shard.set_stroke("#8FA8C4", width=1.8)
            else:
                shard.set_stroke("#33506F", width=1.0)
        sheen = make_soft_blob(
            center=UP * 0.58 + LEFT * 0.52, radius=0.90,
            color=ATOM_EDGE, peak_opacity=0.18,
        )
        self.play(FadeIn(ball), FadeIn(sheen), run_time=1.3, rate_func=EASE)
        self.wait(2.2)

        electrons = VGroup()
        trails = VGroup()
        # 出射角：e2 压到 HUD 带之下、e4 抬到舞台下沿之上
        base_angles = [0.55, 2.45, 3.45, 5.75]
        for i, base in enumerate(base_angles):
            ang = base + float(rng.uniform(-0.16, 0.16))
            outward = np.array([np.cos(ang), np.sin(ang), 0.0])
            tangent = np.array([-np.sin(ang), np.cos(ang), 0.0])
            p0 = outward * (R_ATOM - 0.12)   # 从碎片内部（贴近表面）出发，而不是球外凭空出现
            p1 = p0 + outward * 0.86 + tangent * 0.10
            p2 = p0 + outward * 2.05 + tangent * 0.34
            tt = np.linspace(0.0, 1.0, q(70, 140))[:, None]
            bez = (1 - tt) ** 2 * p0 + 2 * (1 - tt) * tt * p1 + tt**2 * p2
            trail = VMobject().set_points_as_corners(bez)
            trail.set_stroke(color=BEAM, width=1.8, opacity=0.5)
            dot = make_glow_dot(bez[0], radius=0.085, color=BEAM)

            if i == 0:
                # 第一颗电子：球面被顶开一道裂口，光滑表面褪去、
                # 内部碎片结构显影，碎屑喷出（cue: crack）
                self.play(
                    FadeOut(ball),
                    FadeIn(shards),
                    FadeIn(dot, scale=0.4),
                    debris(
                        point=outward * R_ATOM,
                        n=12,
                        color=ATOM_EDGE,
                        speed=1.5,
                        run_time=0.55,
                        scene=self,
                        sound="crack",
                    ),
                    run_time=0.9,
                )
            else:
                self.play(FadeIn(dot, scale=0.4), run_time=0.55, rate_func=EASE)
            self.play(
                Create(trail),
                MoveAlongPath(dot, trail),
                run_time=1.25, rate_func=EASE,
            )
            self.wait(0.5)
            electrons.add(dot)
            trails.add(trail)

        ins = chem_inscription(r"\ce{e^-}", font_size=44)
        self.play(FadeIn(ins), run_time=0.9, rate_func=EASE)
        self.wait(2.4)

        # ── 实心原子真正碎裂：碎片飞散 + 碎屑喷射（cue: crack）──
        self.play(
            FadeOut(ins),
            FadeOut(sheen),
            shatter(
                shards,
                center=ORIGIN,
                run_time=1.0,
                spread=1.25,
                spin=1.5,
                scene=self,
                sound="crack",
            ),
            debris(
                point=ORIGIN,
                n=30,
                color=ATOM_EDGE,
                speed=3.0,
                run_time=0.9,
                scene=self,
                sound=None,
            ),
            run_time=1.0,
        )

        # ── 尺度穿刺：电子束连续穿过原子（cue: whoosh）──
        clear_updaters_recursive(electrons)
        self.play(
            *zoom_through(
                self,
                center=ORIGIN,
                factor=3.6,
                run_time=0.9,
                color=PURE_WHITE,
                peak=0.40,
                exclude=self._hud,
            ),
            run_time=0.9,
        )
        self.play(FadeOut(electrons), FadeOut(trails), run_time=0.8, rate_func=EASE)
        self.wait(0.6)

    # ───────────────────── 子画面 C：葡萄干布丁模型 ─────────────────────
    def scene_c_pudding(self) -> None:
        rng = np.random.default_rng(42)
        R_BLOB = 1.62

        blob = make_soft_blob(
            center=ORIGIN, radius=R_BLOB, color=POSITIVE, peak_opacity=0.42
        )
        shell = make_dashed_circle(
            radius=R_BLOB, color=POSITIVE, num_dashes=q(34, 60), stroke_width=1.4
        )
        shell.set_stroke(opacity=0.62)

        self.play(FadeIn(blob), FadeIn(shell), run_time=1.8, rate_func=EASE)
        self.wait(1.2)

        # 镶嵌在正电介质球内部的微振电子
        phase = ValueTracker(0.0)
        n_e = q(7, 12)
        electrons = VGroup()
        for _ in range(n_e):
            rho = float(rng.uniform(0.0, 1.0)) ** 0.6 * 1.16
            th = float(rng.uniform(0.0, 2 * PI))
            home = np.array([rho * np.cos(th), rho * np.sin(th), 0.0])
            amp = float(rng.uniform(0.09, 0.15))
            k1 = int(rng.integers(2, 5))
            k2 = int(rng.integers(2, 5))
            p1 = float(rng.uniform(0.0, 2 * PI))
            p2 = float(rng.uniform(0.0, 2 * PI))

            dot = make_glow_dot(home, radius=0.055, color=BEAM)

            def upd(mob, h=home, a=amp, kk1=k1, kk2=k2, pp1=p1, pp2=p2):
                ph = phase.get_value()
                mob.move_to(
                    h
                    + np.array(
                        [
                            a * np.sin(kk1 * ph + pp1),
                            a * np.cos(kk2 * ph + pp2),
                            0.0,
                        ]
                    )
                )

            dot.add_updater(upd)
            electrons.add(dot)

        self.play(FadeIn(electrons), run_time=1.4, rate_func=EASE)
        self.wait(0.6)

        ins = inscription(r"\tfrac{m_e}{m_H} \approx \tfrac{1}{1836}", font_size=24)
        self.play(FadeIn(ins), run_time=0.9, rate_func=EASE)
        self.wait(1.8)

        # 电子在介质球内持续微振（相位推进 2π 的整数倍，循环无跳变；压缩到 6s）
        for k in range(2):
            self.play(
                phase.animate.set_value(2 * PI * (k + 1)),
                run_time=2.7, rate_func=linear,
            )
            if k == 0:
                self.wait(0.6)

        # ── 历史锚点：1904 葡萄干布丁模型 ──
        card = history_card(
            "1904", "汤姆孙", "J. J. Thomson", "1856 – 1940", "剑桥", era="II"
        )
        card.move_to([-4.30, 1.35, 0.0])
        self.play(card_in(card), run_time=0.6)
        self.wait(2.2)
        self.play(FadeOut(card), run_time=0.6, rate_func=EASE)

        # ── 清场（先清 updater，再退场）──────────────────────────────
        clear_updaters_recursive(electrons)
        self.play(
            FadeOut(electrons), FadeOut(blob), FadeOut(shell), FadeOut(ins),
            run_time=1.2, rate_func=EASE,
        )
        self.wait(0.8)

