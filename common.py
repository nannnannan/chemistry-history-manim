# -*- coding: utf-8 -*-
"""
common.py — 《化学之美》(The Beauty of Chemistry) 全片共享模块

所有分幕（act0…act8）统一从这里取用：
  1. 时代深空美学色板（Era I / II / III）与画布背景
  2. 发光质感工厂：make_glow_dot / make_soft_blob / make_glow_cloud / make_point_cloud
  3. 双语极简学术标牌 bilingual_plaque + 右上角历史时间进度条 EraTimelineBar
  4. 底部数学铭文 inscription（MathTex）+ 中英文字工厂 zh_text / en_text
  5. 二维真实密度场 DensityField（ImageMobject，可逐帧刷新）
  6. 布局安全区常量与自检工具 safe_report
  7. 画质档位开关 QUALITY_PROFILE（环境变量 CHEM_QUALITY = preview | final）

红线护栏（本模块已自动强制）：
  - 严禁把任何中文字符放进 Tex / MathTex —— 本模块在导入时会给 Tex/MathTex 打补丁，
    一旦检测到 CJK / 全角字符立即抛错，避免 LaTeX 编译崩溃。
  - 3D 场景中的标牌 / 时间条 / 公式必须调用 lock_hud() 锁定在镜头平面。
  - Cairo 渲染器下 PMobject 以“覆盖”方式写入像素：alpha 不会与背景混合，
    因此所有“暗”都必须通过 mix_colors(背景色, 颜色, 强度) 烘焙进 RGB。
"""

from __future__ import annotations

import os
from typing import Callable, Sequence

import numpy as np
from manim import (
    BLACK,
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    UP,
    Circle,
    Cube,
    DashedVMobject,
    Dodecahedron,
    Dot,
    Group,
    Icosahedron,
    FadeOut,
    ImageMobject,
    Line,
    MathTex,
    Octahedron,
    PMobject,
    Rectangle,
    Tex,
    TexTemplate,
    Tetrahedron,
    Text,
    Transform,
    UpdateFromAlphaFunc,
    VGroup,
    config,
    linear,
    rate_functions,
)
from manim.utils.color import color_to_rgba

# ───────────────────────────── 画质档位 ─────────────────────────────
QUALITY_PROFILE = os.environ.get("CHEM_QUALITY", "preview").strip().lower()
if QUALITY_PROFILE not in ("preview", "final"):
    QUALITY_PROFILE = "preview"


def q(preview_value, final_value):
    """按画质档位取值：preview 用低点数/低分辨率，final 用终版参数。"""
    return final_value if QUALITY_PROFILE == "final" else preview_value


# ───────────────────────────── 时代色板 ─────────────────────────────
ERA_PALETTES = {
    "I": {
        "bg": "#0E0C0A",  # 暖炭墨
        "accent": "#D4AF37",  # 炼金暗金
        "aux": ["#C85A32", "#E8DFC8"],  # 朱砂铜红 / 象牙白
    },
    "II": {
        "bg": "#090F1A",  # 深靛蓝
        "accent": "#C7D6E8",  # 精密冷银
        "aux": ["#4FA3D1", "#E5A93C", "#5BC0BE"],  # 钢蓝 / 黄铜金 / 元素青
    },
    "III": {
        "bg": "#04060D",  # 极夜深空黑
        "accent": "#38E8FF",  # 量子电光青
        "aux": ["#FF4D8D", "#7C6CFF", "#FFD166"],  # 负相位品红 / 深空紫 / 光子金
    },
}

TEXT_MAIN = "#F2F6FC"  # 中文主标题
TEXT_SUB = "#9AA7B8"  # 英文极细副标与标签
FORMULA_COLOR = "#E8F1FF"  # 数学铭文

# ───────────────────────────── 布局安全区 ─────────────────────────────
FRAME_HALF_W = 7.11
FRAME_HALF_H = 4.0
SAFE_X = 6.65  # 所有视觉元素 |x| <= 6.65
SAFE_Y = 3.75  # 所有视觉元素 |y| <= 3.75
STAGE_TOP = 2.65  # 中央视觉主舞台 y ∈ [-2.65, 2.65]
STAGE_BOTTOM = -2.65
HUD_BOTTOM = 2.95  # 顶部标牌区 y ∈ [2.95, 3.75]
HUD_BAR_Y = 3.28  # 时间进度条基线
INSCRIPTION_Y = -3.32  # 底部数学铭文区中心（y ∈ [-3.70, -2.95]）

EASE = rate_functions.ease_in_out_cubic
SMOOTH = rate_functions.smooth


# ───────────────────────────── 中英文字工厂 ─────────────────────────────
def zh_text(text: str, font_size: int = 30, color: str = TEXT_MAIN) -> Text:
    """中文主标题 / 中文标签：Noto Serif SC。"""
    return Text(text, font="Noto Serif SC", font_size=font_size, color=color)


def en_text(text: str, font_size: int = 16, color: str = TEXT_SUB) -> Text:
    """英文极细副标与标签：Noto Sans SC。"""
    return Text(text, font="Noto Sans SC", font_size=font_size, color=color)


# ───────────────────────────── 颜色工具 ─────────────────────────────
def _hex_to_rgb(color: str) -> np.ndarray:
    h = color.lstrip("#")
    return np.array([int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)])


def _rgb_to_hex(rgb: Sequence[float]) -> str:
    return "#%02X%02X%02X" % tuple(
        int(round(float(np.clip(v, 0.0, 1.0)) * 255)) for v in rgb
    )


def mix_colors(base: str, other: str, strength: float) -> str:
    """线性混合两色：strength=0 返回 base，strength=1 返回 other。"""
    a, b = _hex_to_rgb(base), _hex_to_rgb(other)
    return _rgb_to_hex((1.0 - strength) * a + strength * b)


def apply_era(scene, era: str) -> dict:
    """把场景背景设为对应时代色，返回该时代色板。"""
    palette = ERA_PALETTES[era]
    scene.camera.background_color = palette["bg"]
    return palette


# ───────────────────────────── 发光质感 ─────────────────────────────
GLOW_HALO_OPACITIES = (0.24, 0.10, 0.04)
GLOW_HALO_SCALES = (1.85, 2.90, 4.20)


def make_glow_dot(
    point=ORIGIN,
    radius: float = 0.05,
    color: str = "#38E8FF",
    core_opacity: float = 1.0,
    halos: int = 3,
) -> VGroup:
    """发光粒子：高亮核心 + 2~3 层递增半径、极低不透明度同心光晕。"""
    core = Dot(
        point=point, radius=radius, color=color, fill_opacity=core_opacity, stroke_width=0
    )
    layers = VGroup()
    for i in range(min(halos, len(GLOW_HALO_OPACITIES))):
        layers.add(
            Dot(
                point=point,
                radius=radius * GLOW_HALO_SCALES[i],
                color=color,
                fill_opacity=GLOW_HALO_OPACITIES[i],
                stroke_width=0,
            )
        )
    glow = VGroup(layers, core)
    glow.halo = layers
    glow.core = core
    return glow


def set_glow_alpha(mob, alpha: float) -> None:
    """整体调节发光粒子（make_glow_dot / make_soft_blob 等）的不透明度。

    ManimCE 0.22 的 Cairo 渲染器读取预计算的 fill_rgbas 数组，直接赋值 mob.fill_opacity 不生效，
    必须走 set_fill()。本函数对每个子对象按其初始不透明度等比缩放，
    从而保持 0.24 / 0.10 / 0.04 的光晕层次（family=False 避免把层次压平）。
    """
    for m in mob.get_family():
        if not hasattr(m, "get_fill_opacity"):
            continue
        base = getattr(m, "_base_fill_opacity", None)
        if base is None:
            base = m.get_fill_opacity()
            m._base_fill_opacity = base
        m.set_fill(opacity=base * alpha, family=False)


def make_glow_dots(points, **kwargs) -> VGroup:
    return VGroup(*[make_glow_dot(point=p, **kwargs) for p in points])


def make_soft_blob(
    center=ORIGIN,
    radius: float = 1.0,
    color: str = "#38E8FF",
    peak_opacity: float = 0.5,
    layers: int = 12,
) -> VGroup:
    """径向衰减柔和光斑（同心圆叠加，指数衰减），用于 2D 光晕与电子密度意象。"""
    blob = VGroup()
    layer_opacity = 1.0 - (1.0 - peak_opacity) ** (1.0 / layers)
    for i in range(layers):
        r = radius * (1.0 - i / layers)
        blob.add(
            Circle(
                radius=r,
                color=color,
                fill_opacity=layer_opacity,
                stroke_width=0,
            ).move_to(center)
        )
    blob.blob_color = color
    return blob


def make_platonic(
    kind: str,
    edge_length: float = 2.0,
    color: str = "#D4AF37",
    fill_opacity: float = 0.12,
    stroke_width: float = 1.6,
    shade_in_3d: bool = True,
) -> VGroup:
    """柏拉图正多面体（3D 场景用）。

    kind: tetrahedron(火) / cube(土) / octahedron(气) / icosahedron(水) / dodecahedron(第五元素)
    返回“面片组”（VGroup of Polygon），可直接 rotate()，也可逐面 shift() 做拆解与重构；
    已清除 Polyhedron 自带的面片 updater，避免与动画互相覆盖。
    """
    key = kind.lower()
    faces_cfg = {
        "fill_color": color,
        "fill_opacity": fill_opacity,
        "stroke_color": color,
        "stroke_width": stroke_width,
        "shade_in_3d": shade_in_3d,
    }
    graph_cfg = {
        "vertex_type": Dot,
        "vertex_config": {"radius": 0.02, "color": color, "fill_opacity": 0.0},
        "edge_config": {"stroke_opacity": 0.0},
    }
    if key in ("tetrahedron", "tetra", "fire"):
        solid = Tetrahedron(edge_length=edge_length, faces_config=faces_cfg, graph_config=graph_cfg)
    elif key in ("octahedron", "octa", "air"):
        solid = Octahedron(edge_length=edge_length, faces_config=faces_cfg, graph_config=graph_cfg)
    elif key in ("icosahedron", "icosa", "water"):
        solid = Icosahedron(edge_length=edge_length, faces_config=faces_cfg, graph_config=graph_cfg)
    elif key in ("dodecahedron", "dodeca", "aether"):
        solid = Dodecahedron(edge_length=edge_length, faces_config=faces_cfg, graph_config=graph_cfg)
    elif key in ("cube", "hexahedron", "earth"):
        cube = Cube(side_length=edge_length)
        cube.set_fill(color, opacity=fill_opacity)
        cube.set_stroke(color, width=stroke_width, opacity=1.0)
        for face in cube:
            face.shade_in_3d = shade_in_3d
        cube.clear_updaters()
        return cube
    else:
        raise ValueError(f"未知的正多面体：{kind}")
    solid.clear_updaters()
    faces = solid.faces
    faces.clear_updaters()
    return faces


def make_dashed_circle(
    radius: float = 1.0,
    color: str = "#38E8FF",
    num_dashes: int = 28,
    stroke_width: float = 1.6,
    center=ORIGIN,
) -> VGroup:
    """虚线圆（用于未知元素空位 / 悬念呼吸）。"""
    return DashedVMobject(
        Circle(radius=radius, color=color, stroke_width=stroke_width).move_to(center),
        num_dashes=num_dashes,
    )


def breathe(mob, scale: float = 1.08, run_time: float = 2.4):
    """呼吸脉动：放大后复原（可循环播放）。"""
    original = mob.copy()

    def updater(m, alpha: float) -> None:
        m.become(original).scale(1.0 + (scale - 1.0) * np.sin(PI * alpha))

    return UpdateFromAlphaFunc(mob, updater, run_time=run_time, rate_func=linear)


# ───────────────────────────── 点云（PMobject） ─────────────────────────────
def _px(size_px: float) -> int:
    """把 1080p 下的像素尺寸换算成当前分辨率的 PMobject 厚度（预览档自动缩小）。"""
    return max(1, int(round(size_px * config.pixel_height / 1080.0)))


def make_point_cloud(
    points,
    colors=None,
    color: str = "#38E8FF",
    size_px: float = 3.0,
    alpha: float = 1.0,
) -> PMobject:
    """轻量矢量点云（Cairo 下可流畅渲染 1200~2500 点）。

    注意：PMobject 以覆盖方式写入像素，alpha 不会与背景混合；
    需要“暗”点请直接传入与背景混合后的颜色（见 make_glow_cloud）。
    """
    pts = np.asarray(points, dtype=float)
    if pts.ndim == 1:
        pts = pts.reshape(1, 3)
    cloud = PMobject(stroke_width=_px(size_px))
    if colors is None:
        cloud.add_points(pts, color=color, alpha=alpha)
    else:
        rgbas = np.array([color_to_rgba(c, alpha) for c in colors])
        cloud.add_points(pts, rgbas=rgbas)
    return cloud


def make_glow_cloud(
    points,
    color: str = "#38E8FF",
    colors=None,
    core_px: float = 3.0,
    halo_px: float = 8.0,
    halo_strength: float = 0.26,
    brightness=None,
    bg: str = "#04060D",
) -> Group:
    """PMobject 双层发光点云：外层大而暗的光晕 + 内层小而亮的核心。

    colors 可为每点颜色（用于正负相位着色）；brightness 为每点亮度系数（0~1），
    会被烘焙进 RGB（因为 PMobject 的 alpha 不参与混合）。
    返回 Group(halo, core)；3D 场景中直接 add 即可（点会被 3D 相机投影）。
    """
    pts = np.asarray(points, dtype=float)
    n = len(pts)
    base = list(colors) if colors is not None else [color] * n
    if brightness is None:
        bright = np.ones(n)
    else:
        bright = np.clip(np.asarray(brightness, dtype=float), 0.0, 1.0)
    halo_cols = [mix_colors(bg, c, halo_strength * float(b)) for c, b in zip(base, bright)]
    core_cols = [mix_colors(bg, c, float(b)) for c, b in zip(base, bright)]
    halo = make_point_cloud(pts, colors=halo_cols, size_px=halo_px)
    core = make_point_cloud(pts, colors=core_cols, size_px=core_px)
    cloud = Group(halo, core)
    cloud.halo = halo
    cloud.core = core
    return cloud


def fit_cloud(
    points,
    radius: float = 2.2,
    percentile: float = 99.0,
    clip_radius: float | None = None,
    n_keep: int | None = None,
    extras: Sequence = (),
    mode: str = "clamp",
):
    """把采样点云按分位半径缩放到画面半径，并把长尾离群点约束在安全球域内。

    mode="clamp"（默认）：超出安全球半径的点沿径向拉回球面（点数不变，便于形态间 Transform）；
    mode="drop"：直接丢弃离群点。
    extras 中的等长数组（如 psi / density）会被同步筛选；n_keep 用于截取固定点数。
    """
    pts = np.array(points, dtype=float)
    r = np.linalg.norm(pts, axis=1)
    scale = float(radius / np.percentile(r, percentile))
    pts = pts * scale
    clip = clip_radius if clip_radius is not None else radius * 1.12
    rr = np.linalg.norm(pts, axis=1)
    if mode == "clamp":
        over = rr > clip
        if over.any():
            pts[over] = pts[over] * (clip / rr[over])[:, None]
        idx = np.arange(len(pts))
    else:
        idx = np.flatnonzero(rr <= clip)
    if n_keep is not None:
        if len(idx) < n_keep:
            raise ValueError(f"fit_cloud: 裁剪后仅剩 {len(idx)} 点，不足所需 {n_keep} 点")
        idx = idx[:n_keep]
    if not extras:
        return pts[idx]
    return tuple([pts[idx]] + [np.asarray(e)[idx] for e in extras])


# ───────────────────────────── 3D 投影辅助 ─────────────────────────────
def _refresh_camera(scene) -> None:
    """让相机旋转矩阵与当前 phi/theta 同步。

    ThreeDCamera 只在 capture_mobjects（渲染每一帧）时调用 reset_rotation_matrix()，
    set_camera_orientation() 只改 tracker；因此在 construct() 里直接读 get_rotation_matrix()
    会拿到过期的矩阵，必须先手动刷新。
    """
    cam = scene.camera
    if hasattr(cam, "reset_rotation_matrix"):
        cam.reset_rotation_matrix()


def camera_axes(scene):
    """返回当前 3D 相机的“画面右 / 画面上”方向（世界坐标单位向量）。"""
    _refresh_camera(scene)
    rot = np.asarray(scene.camera.get_rotation_matrix(), dtype=float)
    return np.array(rot[0], dtype=float), np.array(rot[1], dtype=float)


def project_xy(scene, points) -> np.ndarray:
    """用当前 3D 相机把三维点投影到画面坐标，返回 (N,2) 的 (x, y)。"""
    _refresh_camera(scene)
    cam = scene.camera
    pts = np.asarray(points, dtype=float)
    return np.array([cam.project_point(np.array(p, dtype=float))[:2] for p in pts])


def projected_bounds(scene, points) -> tuple:
    """返回点集在当前相机下的画面包围盒 (xmin, xmax, ymin, ymax)。"""
    proj = project_xy(scene, points)
    return (
        float(proj[:, 0].min()),
        float(proj[:, 0].max()),
        float(proj[:, 1].min()),
        float(proj[:, 1].max()),
    )


def fit_cloud_to_frame(
    scene,
    points,
    half_y: float = 2.30,
    half_x: float = 6.00,
    percentile: float = 99.5,
    target: tuple = (0.0, 0.0),
    n_keep: int | None = None,
    extras: Sequence = (),
):
    """把 3D 点云缩放 / 平移，使它在当前相机下的投影包围盒落在舞台安全区内。

    3D 场景中点云的“屏幕高度”取决于相机俯仰角，直接按 3D 半径缩放容易压到底部公式；
    本函数按投影结果迭代拟合（默认投影高度限制在 y ∈ [-2.30, 2.30]）。
    必须在 set_camera_orientation() 之后调用；返回与输入同结构的点（extras 同步截取）。
    """
    _refresh_camera(scene)
    pts = np.array(points, dtype=float)
    pts = pts - pts.mean(axis=0)
    right, up = camera_axes(scene)
    scale = 1.0
    offset = np.zeros(3)
    for _ in range(5):
        proj = project_xy(scene, pts * scale + offset)
        cx, cy = float(np.mean(proj[:, 0])), float(np.mean(proj[:, 1]))
        hx = float(np.percentile(np.abs(proj[:, 0] - cx), percentile))
        hy = float(np.percentile(np.abs(proj[:, 1] - cy), percentile))
        scale *= min(half_x / max(hx, 1e-6), half_y / max(hy, 1e-6))
        proj = project_xy(scene, pts * scale + offset)
        dx = target[0] - float(np.mean(proj[:, 0]))
        dy = target[1] - float(np.mean(proj[:, 1]))
        offset = offset + dx * right + dy * up
    out = pts * scale + offset
    if n_keep is not None:
        out = out[:n_keep]
        if not extras:
            return out
        return tuple([out] + [np.asarray(e)[:n_keep] for e in extras])
    if not extras:
        return out
    return tuple([out] + [np.asarray(e) for e in extras])


def make_stardust(
    n: int = 160,
    seed: int = 7,
    color: str = TEXT_SUB,
    bg: str = "#04060D",
    x_range: tuple = (-6.6, 6.6),
    y_range: tuple = (-2.6, 2.6),
    size_px: float = 2.0,
    strength: tuple = (0.16, 0.62),
) -> PMobject:
    """背景星尘（极克制）。3D 场景中请用 add_fixed_in_frame_mobjects 固定在画面上。"""
    rng = np.random.default_rng(seed)
    pts = np.column_stack(
        [
            rng.uniform(x_range[0], x_range[1], n),
            rng.uniform(y_range[0], y_range[1], n),
            np.zeros(n),
        ]
    )
    s = rng.uniform(strength[0], strength[1], n)
    cols = [mix_colors(bg, color, float(v)) for v in s]
    return make_point_cloud(pts, colors=cols, size_px=size_px)


# ───────────────────────────── 二维密度场 ─────────────────────────────
class DensityField(ImageMobject):
    """可逐帧刷新的二维真实密度场（ImageMobject）。

    density_fn(X, Y) -> 数组（X、Y 为 numpy 网格）。用法：
        field = DensityField(fn, x_range=(-3, 3), y_range=(-2, 2))
        field.add_updater(lambda m: m.refresh())      # 退场前务必 field.clear_updaters()
    """

    def __init__(
        self,
        density_fn: Callable,
        x_range: tuple = (-3.0, 3.0),
        y_range: tuple = (-2.0, 2.0),
        grid_w: int = 320,
        grid_h: int = 214,
        color: str = "#38E8FF",
        gamma: float = 0.55,
        max_density: float | None = None,
        opacity: float = 1.0,
        edge_fade: float = 0.10,
        **kwargs,
    ) -> None:
        self.density_fn = density_fn
        self.field_x_range = tuple(x_range)
        self.field_y_range = tuple(y_range)
        self.grid_w = grid_w
        self.grid_h = grid_h
        self.field_color = color
        self.gamma = gamma
        self.max_density = max_density
        self.field_opacity = opacity
        self.edge_fade = edge_fade
        super().__init__(self._render(), **kwargs)
        self.stretch_to_fit_width(x_range[1] - x_range[0])
        self.stretch_to_fit_height(y_range[1] - y_range[0])
        self.move_to([(x_range[0] + x_range[1]) / 2.0, (y_range[0] + y_range[1]) / 2.0, 0.0])

    def _render(self) -> np.ndarray:
        xs = np.linspace(self.field_x_range[0], self.field_x_range[1], self.grid_w)
        ys = np.linspace(self.field_y_range[1], self.field_y_range[0], self.grid_h)
        X, Y = np.meshgrid(xs, ys)
        D = np.asarray(self.density_fn(X, Y), dtype=float)
        D = np.clip(D, 0.0, None)
        ref = self.max_density if self.max_density else (float(D.max()) if D.max() > 0 else 1.0)
        V = np.clip(D / ref, 0.0, 1.0) ** self.gamma
        if self.edge_fade and self.edge_fade > 0:
            V = V * self._edge_mask()
        rgb = _hex_to_rgb(self.field_color)
        arr = np.zeros((self.grid_h, self.grid_w, 4), dtype=np.uint8)
        arr[..., 0] = int(round(rgb[0] * 255))
        arr[..., 1] = int(round(rgb[1] * 255))
        arr[..., 2] = int(round(rgb[2] * 255))
        arr[..., 3] = np.clip(V * self.field_opacity * 255.0, 0, 255).astype(np.uint8)
        return arr

    def _edge_mask(self) -> np.ndarray:
        """边缘羽化：让密度场四周平滑淡出，避免露出矩形硬边。"""
        f = float(self.edge_fade)

        def ramp(t: np.ndarray) -> np.ndarray:
            d = np.clip(np.minimum(t, 1.0 - t) / f, 0.0, 1.0)
            return d * d * (3.0 - 2.0 * d)

        mx = ramp(np.linspace(0.0, 1.0, self.grid_w))
        my = ramp(np.linspace(0.0, 1.0, self.grid_h))
        return np.outer(my, mx)

    def refresh(self, density_fn: Callable | None = None):
        if density_fn is not None:
            self.density_fn = density_fn
        self.pixel_array = self._render()
        self.orig_alpha_pixel_array = self.pixel_array[:, :, 3].copy()
        return self


# ───────────────────────────── 双语标牌 / 时间进度条 ─────────────────────────────
def bilingual_plaque(
    zh_title: str,
    en_subtitle: str,
    era: str = "II",
    accent: str | None = None,
    zh_size: int = 30,
    en_size: int = 16,
) -> VGroup:
    """左上角极简双语标牌（中文思源宋体 + 英文思源黑体 + 一道时代强调色竖线）。"""
    accent = accent or ERA_PALETTES[era]["accent"]
    rule = Line(ORIGIN, DOWN * 0.54, stroke_width=2.4, color=accent)
    title = zh_text(zh_title, font_size=zh_size, color=TEXT_MAIN)
    subtitle = en_text(en_subtitle, font_size=en_size, color=TEXT_SUB)
    block = VGroup(title, subtitle).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    plaque = VGroup(rule, block).arrange(RIGHT, buff=0.22)
    plaque.align_to(np.array([-SAFE_X, 0.0, 0.0]), LEFT)
    plaque.align_to(np.array([0.0, SAFE_Y, 0.0]), UP)
    plaque.set_z_index(10)
    return plaque


ACT_YEAR_LABELS = [
    "450 BCE",
    "400 BCE",
    "1661",
    "1869",
    "1897",
    "1911",
    "1913",
    "1926",
    "Present",
]


class EraTimelineBar(VGroup):
    """右上角极细历史时间进度条：9 个里程碑刻度（对应 Act 0–8），高亮当前年代。

    transition_to(i) 返回一组动画，可在一幕内推进年代（例如 Act 2：1661 → 1811）。
    """

    def __init__(
        self,
        act_index: int,
        era: str = "II",
        label: str | None = None,
        width: float = 3.3,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.era = era
        self.act_index = int(act_index)
        self.bar_width = width
        self.labels_text = list(ACT_YEAR_LABELS)
        if label:
            self.labels_text[self.act_index] = label
        self.accent = ERA_PALETTES[era]["accent"]
        self.x_right = SAFE_X - 0.06  # 内缩，保证末端刻度点不越出安全区
        self.x_left = SAFE_X - width + 0.06
        self.y = HUD_BAR_Y
        n = len(self.labels_text)
        self.tick_xs = np.linspace(self.x_left, self.x_right, n)

        self.base = Line(
            [self.x_left, self.y, 0.0],
            [self.x_right, self.y, 0.0],
            stroke_width=1.2,
            color=TEXT_SUB,
        ).set_opacity(0.32)
        self.progress = Line(
            [self.x_left, self.y, 0.0],
            [self.tick_xs[self.act_index], self.y, 0.0],
            stroke_width=2.2,
            color=self.accent,
        )
        self.ticks = VGroup(*[self._make_tick(i) for i in range(n)])
        self.labels = VGroup()
        for i, (x, text) in enumerate(zip(self.tick_xs, self.labels_text)):
            t = en_text(text, font_size=15, color=self.accent)
            t.move_to([x, self.y + 0.30, 0.0])
            if t.get_left()[0] < self.x_left:
                t.align_to(np.array([self.x_left, 0.0, 0.0]), LEFT)
            if t.get_right()[0] > self.x_right:
                t.align_to(np.array([self.x_right, 0.0, 0.0]), RIGHT)
            t.set_opacity(1.0 if i == self.act_index else 0.0)
            self.labels.add(t)
        self.add(self.base, self.progress, self.ticks, self.labels)
        self.set_z_index(10)

    def _make_tick(self, i: int) -> Dot:
        x = self.tick_xs[i]
        if i == self.act_index:
            return Dot([x, self.y, 0.0], radius=0.058, color=self.accent, stroke_width=0)
        if i < self.act_index:
            return Dot(
                [x, self.y, 0.0], radius=0.034, color=self.accent, fill_opacity=0.75, stroke_width=0
            )
        return Dot(
            [x, self.y, 0.0], radius=0.034, color=TEXT_SUB, fill_opacity=0.32, stroke_width=0
        )

    def transition_to(self, act_index: int, label: str | None = None) -> list:
        """返回把高亮推进到 act_index 的动画列表。"""
        act_index = int(act_index)
        if label:
            self.labels_text[act_index] = label
            new_label = en_text(label, font_size=15, color=self.accent)
            new_label.move_to([self.tick_xs[act_index], self.y + 0.30, 0.0])
            if new_label.get_left()[0] < self.x_left:
                new_label.align_to(np.array([self.x_left, 0.0, 0.0]), LEFT)
            if new_label.get_right()[0] > self.x_right:
                new_label.align_to(np.array([self.x_right, 0.0, 0.0]), RIGHT)
            self.labels[act_index].become(new_label)
            self.labels[act_index].set_opacity(0.0)
        self.act_index = act_index
        anims = [
            Transform(
                self.progress,
                Line(
                    [self.x_left, self.y, 0.0],
                    [self.tick_xs[act_index], self.y, 0.0],
                    stroke_width=2.2,
                    color=self.accent,
                ),
            )
        ]
        for i, dot in enumerate(self.ticks):
            anims.append(Transform(dot, self._make_tick(i)))
        for i, text in enumerate(self.labels):
            anims.append(text.animate.set_opacity(1.0 if i == act_index else 0.0))
        return anims


def build_hud(
    act_index: int,
    zh_title: str,
    en_subtitle: str,
    era: str,
    year_label: str | None = None,
):
    """一次性生成左上角双语标牌 + 右上角时间进度条。"""
    return (
        bilingual_plaque(zh_title, en_subtitle, era=era),
        EraTimelineBar(act_index, era=era, label=year_label),
    )


def lock_hud(scene, *mobs) -> None:
    """ThreeDScene 中把标牌 / 时间条 / 公式锁定在镜头平面（防 3D 歪斜）。

    注意：ThreeDScene.add_fixed_in_frame_mobjects 会**同时把对象加入场景**（立即可见）。
    因此本函数只适合“开场就要在场”的 HUD（标牌、时间条、星尘、图例）。
    需要延后出现的元素（例如几段不同时刻浮现的铭文）请改用 lock_only()。
    """
    scene.add_fixed_in_frame_mobjects(*mobs)


def lock_only(scene, *mobs) -> None:
    """只把对象登记为“固定在镜头平面”，**不加入场景**（不会立即可见）。

    用于 3D 场景中延后出现 / 需要淡入淡出的标牌、公式、标签：
    先 lock_only(self, formula)，之后 self.play(FadeIn(formula)) 即可正常淡入且不随相机倾斜。
    """
    scene.renderer.camera.add_fixed_in_frame_mobjects(*mobs)


# ───────────────────────────── 公式与铭文 ─────────────────────────────
def _assert_no_cjk(tex: str) -> None:
    for ch in tex:
        code = ord(ch)
        if (
            0x4E00 <= code <= 0x9FFF
            or 0x3000 <= code <= 0x303F
            or 0xFF00 <= code <= 0xFFEF
            or 0x3400 <= code <= 0x4DBF
        ):
            raise ValueError(
                f"Tex/MathTex 严禁包含中文或全角字符（发现 {ch!r}）：{tex!r}。"
                " 中文请一律用 zh_text()/en_text()（Text 组件）。"
            )


def _install_cjk_guard() -> None:
    for cls in (Tex, MathTex):
        original_init = cls.__init__

        def make_wrapper(original):
            def wrapper(self, *args, **kwargs):
                for arg in args:
                    if isinstance(arg, str):
                        _assert_no_cjk(arg)
                    elif isinstance(arg, (list, tuple)):
                        for item in arg:
                            if isinstance(item, str):
                                _assert_no_cjk(item)
                return original(self, *args, **kwargs)

            return wrapper

        cls.__init__ = make_wrapper(original_init)


_install_cjk_guard()


def inscription(
    tex: str,
    font_size: int = 30,
    color: str = FORMULA_COLOR,
    y: float = INSCRIPTION_Y,
    x: float = 0.0,
    tex_template=None,
) -> MathTex:
    """底部数学铭文（仅在核心揭示时刻浮现的 1 行精炼公式）。"""
    mob = MathTex(tex, font_size=font_size, color=color, tex_template=tex_template)
    mob.move_to([x, y, 0.0])
    mob.set_z_index(10)
    return mob


def formula(tex: str, font_size: int = 30, color: str = FORMULA_COLOR) -> MathTex:
    """通用 MathTex 公式（纯数学模式）。"""
    return MathTex(tex, font_size=font_size, color=color)


_CHEM_TEMPLATE = None


def chem_tex_template():
    """带 mhchem 的 TeX 模板（化学式用 \\ce{...}）。"""
    global _CHEM_TEMPLATE
    if _CHEM_TEMPLATE is None:
        template = TexTemplate()
        template.add_to_preamble(r"\usepackage[version=4]{mhchem}")
        _CHEM_TEMPLATE = template
    return _CHEM_TEMPLATE


def chem(tex: str, font_size: int = 30, color: str = FORMULA_COLOR) -> MathTex:
    """化学式（mhchem）：例如 chem(r"\\ce{H2O}")、chem(r"\\ce{CO2}")、chem(r"\\ce{e^-}")。"""
    return MathTex(tex, tex_template=chem_tex_template(), font_size=font_size, color=color)


def chem_inscription(tex: str, font_size: int = 30, color: str = FORMULA_COLOR, y: float = INSCRIPTION_Y, x: float = 0.0) -> MathTex:
    """底部化学式铭文（mhchem）。"""
    return inscription(tex, font_size=font_size, color=color, y=y, x=x, tex_template=chem_tex_template())


# ───────────────────────────── 跨幕黑场过渡 ─────────────────────────────
def black_curtain(scene, opacity: float = 1.0):
    """全屏黑色遮罩（已加入场景，z_index 最高；3D 场景自动锁定在镜头平面）。"""
    rect = Rectangle(
        width=config.frame_width + 0.6,
        height=config.frame_height + 0.6,
        stroke_width=0,
        fill_color=BLACK,
        fill_opacity=opacity,
    )
    rect.set_z_index(100)
    if hasattr(scene, "add_fixed_in_frame_mobjects"):
        scene.add_fixed_in_frame_mobjects(rect)
    scene.add(rect)
    return rect


def open_from_black(scene, *intro_anims, run_time: float = 0.8):
    """开场：全黑遮罩淡出，同时播放入场动画（跨幕拼接无痕）。

    用法：self.open_from_black(FadeIn(plaque), FadeIn(bar), run_time=0.8)
    """
    curtain = black_curtain(scene, opacity=1.0)
    scene.play(FadeOut(curtain), *intro_anims, run_time=run_time, rate_func=EASE)


def close_to_black(scene, *outro_anims, run_time: float = 0.9):
    """收尾：退场动画与全黑遮罩淡入同时进行，最后停在全黑。

    用法：self.close_to_black(FadeOut(everything), run_time=0.9)
    """
    curtain = black_curtain(scene, opacity=0.0)
    scene.play(*outro_anims, curtain.animate.set_fill(BLACK, opacity=1.0), run_time=run_time, rate_func=EASE)


# ───────────────────────────── 布局自检 ─────────────────────────────
def safe_report(*mobs) -> list:
    """返回越出安全区（|x| > 6.65 或 |y| > 3.75）的元素描述列表；空列表表示合规。"""
    problems = []
    for mob in mobs:
        if mob is None:
            continue
        left, right = mob.get_left()[0], mob.get_right()[0]
        bottom, top = mob.get_bottom()[1], mob.get_top()[1]
        if (
            left < -SAFE_X - 1e-6
            or right > SAFE_X + 1e-6
            or bottom < -SAFE_Y - 1e-6
            or top > SAFE_Y + 1e-6
        ):
            problems.append(
                f"{type(mob).__name__}: x∈[{left:.2f},{right:.2f}] y∈[{bottom:.2f},{top:.2f}] 越出安全区"
            )
    return problems


def fade_to_invisible(*mobs) -> list:
    """返回把若干对象淡出到不可见的动画列表（播放后请自行 scene.remove() 清理）。

    注意：ManimCE 的 FadeOut 在 clean_up_from_scene 里会把对象状态还原（interpolate(0)），
    因此对“仍留在场景中的某个组的子对象”做 FadeOut 会被撤销、重新出现。
    这类子对象请改用本函数（等价于 m.animate.set_opacity(0)），它不会在结束时还原状态。
    """
    return [m.animate.set_opacity(0.0) for m in mobs]


def clear_updaters_recursive(mob) -> None:
    """退场前清空自身与全部子对象的 updater（防 always_redraw 残留）。"""
    for m in mob.get_family():
        m.clear_updaters()
