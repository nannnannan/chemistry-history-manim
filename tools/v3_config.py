# -*- coding: utf-8 -*-
"""v3_config.py — V3 成片结构（片段键 / 篇章 / 字幕 / 节拍网格），所有 V3 工具共享。

路径约定（环境变量）：
  CHEM_MEDIA_DIR  渲染产物根目录（默认 <repo>/media）
  CHEM_BUILD_DIR  构建目录（默认 <repo>/output）
  CHEM_SFX_DIR    SFX 事件 JSON 目录（默认 <BUILD>/sfx）
"""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEDIA = Path(os.environ.get("CHEM_MEDIA_DIR", str(ROOT / "media")))
BUILD = Path(os.environ.get("CHEM_BUILD_DIR", str(ROOT / "output")))
EDIT = BUILD / "edit"
TRIM_DIR = EDIT / "trimmed"
TRIM_MAP = EDIT / "trim_map.json"
SFX_DIR = Path(os.environ.get("CHEM_SFX_DIR", str(BUILD / "sfx")))
AUDIO_DIR = BUILD / "audio"
FINAL_DIR = BUILD / "final"
OUT = FINAL_DIR / "beauty_of_chemistry_v3_1080p60.mp4"


def clip_rel(module: str, scene: str, quality: str = "1080p60") -> str:
    """渲染产物相对 MEDIA 的路径（与 render.sh / render.ps1 的约定一致）。"""
    return f"{module}/videos/{module}/{quality}/{scene}.mp4"


# 片段键 → 源文件 / 场景类。fixed=True 的片段不裁剪、不提速（按配乐节拍直接编排）。
CLIPS = {
    "act0": dict(module="act0_prologue", scene="Prologue", fixed=True),  # 冷开场
    "act1": dict(module="act1_elements", scene="ClassicalElements"),
    "act2": dict(module="act2_dalton", scene="SolidAtoms"),
    "act3": dict(module="act3_periodic", scene="PeriodicOrder"),
    "act4": dict(module="act4_thomson", scene="ThomsonElectron"),
    "act5": dict(module="act5_rutherford", scene="RutherfordScattering"),
    "act6": dict(module="act6_bohr", scene="BohrSpectrum"),
    "act7a": dict(module="act7_schrodinger", scene="DeBroglieRadial"),
    "act7b": dict(module="act7_schrodinger", scene="Orbitals3D"),
    "lewis": dict(module="act9_lewis_vb", scene="LewisOctet"),
    "vb": dict(module="act9_lewis_vb", scene="ValenceBond"),
    "mo": dict(module="act9_mo_hybrid", scene="MolecularOrbital"),
    "act8a": dict(module="act8_bonds", scene="MorseBond"),
    "hyb": dict(module="act9_mo_hybrid", scene="Hybridization"),
    "act8b": dict(module="act8_bonds", scene="TetrahedralFinale"),
    "act10": dict(module="act10_finale", scene="Finale", fixed=True),  # 终章
}

# 个别片段可覆盖静帧保留时长（内容偏短的场景少剪一些）
KEEP_OVERRIDE = {"lewis": 1.6, "vb": 1.6, "mo": 1.6, "hyb": 1.6}

# 终章配乐：从 cici_c.mp3 的一个强拍（275.2247s）起取 22 小节（88 BPM）。
# 场景按 60fps 量化：拍 41 帧 / 小节 164 帧 → 22 小节 = 3608 帧 = 60.1333s。
FINALE = dict(
    song="output/audio/cici_c.mp3",
    start=275.2247,
    duration=22 * 164 / 60.0,
    bpm=88.0,
    beat=41 / 60.0,
    bar=164 / 60.0,
    cut_name="finale_cut.mp3",
    grid_name="finale_grid.json",
)

# ── 分段配置：每段一首歌、一张节拍网格、一组幕与字幕 ─────────────────────────
# 幕：key=片段键；start/end=该曲时间轴上的幕边界（必须落在拍点上）；
#     hl_orig=高光时刻（原片秒）；fixed=True 的片段按原速放入（冷开场 / 终章）。
PARTS = [
    dict(
        name="part1",
        title="上篇 · 解剖原子",
        song="output/audio/cici_cut.mp3",
        grid="output/audio/cici_cut_grid.json",
        auto=True,  # act1–act6 的边界由动态规划排到小节线上（V3 各幕时长已变，手工边界会失衡）
        song_len=190.71,  # 末幕收在最后一个拍点
        acts=[
            dict(key="act0", fixed=True, start=0.00, end=13.60),
            dict(key="act1", start=13.60, end=45.60, hl_orig=36.00, hl_name="Atomos 降临 · 尺度穿刺"),
            dict(key="act2", start=45.60, end=68.00, hl_orig=8.70, hl_name="2H₂+O₂→2H₂O 重组完成"),
            dict(key="act3", start=68.00, end=93.60, hl_orig=15.20, hl_name="类铝/类硅空位被填补"),
            dict(key="act4", start=93.60, end=132.00, hl_orig=8.27, hl_name="阴极射线命中荧光屏"),
            dict(key="act5", start=132.00, end=160.80, hl_orig=8.20, hl_name="原子核反冲闪光"),
            dict(key="act6", start=160.80, end=190.71, hl_orig=23.07, hl_name="Hα 光子点亮谱线"),
        ],
        captions=[
            ("act0", 10.70, 13.30, "但追问已经开始：万物由什么组成？"),
            ("act1", 0.9, 12.5, "柏拉图猜想：万物由火、土、气、水四种元素构成"),
            ("act1", 12.8, 22.5, "每种元素对应一种正多面体——最早的几何原子论"),
            ("act1", 32.5, 47.5, "德谟克利特猜想：物质由不可再分的“原子”组成"),
            ("act2", 0.8, 15.2, "1661年波义耳提出“元素”概念；拉瓦锡发现质量守恒"),
            ("act2", 17.6, 32.2, "1803年，道尔顿把原子变成可计算的实心小球"),
            ("act3", 0.8, 13.5, "1869年，门捷列夫在 63 种元素中寻找秩序"),
            ("act3", 14.0, 19.8, "他发现性质周期性重复，并大胆预言未知元素"),
            ("act3", 20.4, 29.5, "预言成真：类铝、类硅依次被发现，周期律确立"),
            ("act3", 30.5, 41.0, "但原子仍被看作不可再分的实心小球"),
            ("act4", 0.8, 7.8, "1897年，汤姆孙发现阴极射线在电场中偏转"),
            ("act4", 8.6, 15.8, "荧光屏上的亮点：阴极射线由带负电的微粒组成"),
            ("act4", 16.6, 29.4, "原子里还有更小的微粒——电子"),
            ("act4", 30.5, 40.5, "不可再分的原子，被劈开了"),
            ("act4", 41.5, 52.5, "1904年，汤姆孙提出「葡萄干布丁」模型"),
            ("act5", 0.8, 7.6, "1911年，卢瑟福用α粒子轰击金箔：绝大多数粒子直接穿过"),
            ("act5", 8.4, 16.6, "极少数被大角度反弹：中心藏着一个致密的核"),
            ("act5", 17.5, 28.0, "原子内部几乎全是真空——质量集中在极小的原子核里"),
            ("act5", 28.8, 39.5, "但经典物理无法解释：电子为何不坠入原子核？"),
            ("act5", 40.5, 49.6, "按经典电动力学，绕核运动的电子会不断辐射能量"),
            ("act5", 50.2, 56.6, "经典物理危机：电子将在 10⁻¹¹ 秒内螺旋坠入原子核"),
            ("act6", 0.8, 9.5, "1913年，玻尔提出量子化轨道：电子只能处在分立的能级上"),
            ("act6", 10.0, 18.8, "电子在定态轨道上不辐射能量——原子因此稳定"),
            ("act6", 19.4, 31.0, "电子跃迁释放光子，氢原子光谱被精确解释"),
            ("act6", 31.6, 43.0, "巴尔末线系：Hα 656 nm、Hβ 486 nm、Hγ 434 nm、Hδ 410 nm"),
            ("act6", 43.8, 55.5, "量子化不是假设，而是原子世界的语法"),
        ],
    ),
    dict(
        name="part2",
        title="下篇 · 编织化学键",
        song="output/audio/mingyue.mp3",
        grid="output/audio/mingyue_grid.json",
        auto=True,  # 幕边界由动态规划自动排布（切点取小节线，倍率最均匀）
        song_offset=2.66,  # 从第一个强拍起用：上一段的 Riser 正好收在这里
        acts=[
            dict(key="act7a", hl_orig=12.33, hl_name="n=3 驻波闭合"),
            dict(key="act7b", hl_orig=17.60, hl_name="3d_z² 环腰哑铃成形"),
            dict(key="lewis", hl_orig=12.67, hl_name="八隅体点亮"),
            dict(key="vb", hl_orig=12.60, hl_name="电子配对成 σ 键"),
            dict(key="mo", hl_orig=20.93, hl_name="O₂ 键级 2 与顺磁性"),
            dict(key="act8a", hl_orig=20.93, hl_name="共价键形成"),
            dict(key="hyb", hl_orig=13.07, hl_name="109.5° 数值定格"),
            dict(key="act8b", hl_orig=17.30, hl_name="金色正四面体浮现"),
        ],
        captions=[
            ("act7a", 0.8, 6.5, "德布罗意：电子也是波"),
            ("act7a", 7.0, 22.5, "只有整数个波长才能首尾相接——轨道被“锁定”"),
            ("act7a", 23.2, 39.8, "1926年，薛定谔建立波函数方程：电子是概率分布"),
            ("act7b", 0.8, 13.5, "波函数的平方给出概率：电子是概率云"),
            ("act7b", 14.0, 21.5, "1s 球对称 → 2p 哑铃形 → 3d 环腰"),
            ("act7b", 22.0, 28.6, "概率云取代了经典轨道：电子没有确定的位置"),
            ("lewis", 3.2, 11.8, "1916年，Lewis：原子通过共用电子对达到八隅体"),
            ("lewis", 12.2, 26.5, "共用电子对就是共价键——化学键第一次有了清晰的图像"),
            ("vb", 0.8, 12.0, "1927年，Heitler 与 London：电子配对、轨道最大重叠"),
            ("vb", 12.8, 27.0, "σ 键头碰头、π 键肩并肩——双键是 1σ + 1π"),
            ("mo", 0.8, 10.2, "分子轨道理论：原子轨道组合成成键与反键轨道"),
            ("mo", 10.6, 22.0, "键级 =（成键电子 − 反键电子）/ 2：H₂ 为 1，He₂ 不存在，O₂ 为 2"),
            ("mo", 22.4, 27.5, "电子不再属于某个原子——苯的 π 电子离域在整环上"),
            ("act8a", 0.8, 20.0, "两个氢原子靠近，电子云交叠：相长叠加形成共价键"),
            ("act8a", 20.6, 29.5, "成键释放能量：键长 0.74 Å，键能 4.75 eV"),
            ("act8a", 30.0, 41.0, "相消叠加则形成反键：核间出现节面"),
            ("act8a", 41.8, 50.8, "1929年，莫尔斯势能曲线：化学键的强度与长度第一次被精确刻画"),
            ("hyb", 0.8, 8.5, "1931年，Pauling：s 与 p 轨道杂化"),
            ("hyb", 9.0, 22.0, "sp 直线 180°、sp² 平面三角 120°、sp³ 正四面体 109.5°"),
            ("act8b", 0.8, 19.5, "量子力学解释化学键：碳 sp³ 杂化，键角 109.5°"),
            ("act8b", 20.6, 35.5, "我们无法直接看见微观世界，只能一点点逼近真理"),
            ("act8b", 36.2, 43.5, "从哲思几何到量子几何：2500年的追问有了答案"),
        ],
    ),
    dict(
        name="part3",
        title="终章 · 万物创造",
        song=None,  # 由 tools/prep_finale_audio.py 从 cici_c.mp3 切出（见 FINALE）
        grid=None,
        acts=[dict(key="act10", fixed=True, start=0.0, end=FINALE["duration"])],
        captions=[],  # 终章题字在画面内，不用字幕
    ),
]

# 最小可验证样片：冷开场 + act5 卢瑟福爆点（同一首配乐的前 42.4s）
SAMPLE_PARTS = [
    dict(
        name="sample",
        title="样片 · 冷开场 + 卢瑟福爆点",
        song="output/audio/cici_cut.mp3",
        grid="output/audio/cici_cut_grid.json",
        acts=[
            dict(key="act0", fixed=True, start=0.00, end=13.60),
            dict(key="act5", start=13.60, end=42.40, hl_orig=8.20, hl_name="原子核反冲闪光"),
        ],
        captions=[
            ("act0", 10.70, 13.30, "但追问已经开始：万物由什么组成？"),
            ("act5", 0.8, 7.6, "1911年，卢瑟福用α粒子轰击金箔：绝大多数粒子直接穿过"),
            ("act5", 8.4, 16.6, "极少数被大角度反弹：中心藏着一个致密的核"),
            ("act5", 17.5, 28.0, "原子内部几乎全是真空——质量集中在极小的原子核里"),
            ("act5", 28.8, 39.5, "但经典物理无法解释：电子为何不坠入原子核？"),
            ("act5", 40.5, 49.6, "按经典电动力学，绕核运动的电子会不断辐射能量"),
            ("act5", 50.2, 56.6, "经典物理危机：电子将在 10⁻¹¹ 秒内螺旋坠入原子核"),
        ],
    ),
]

# ── 字幕样式（V3：底部居中、无底框、柔和阴影、衬线体） ─────────────────────────
ASS_CAPTION_STYLE = dict(
    font="Noto Serif SC",
    size=40,
    primary="&H00FCF6F2",  # #F2F6FC（ASS 为 AABBGGRR）
    outline_colour="&H96000000",
    back_colour="&H78000000",
    outline=0.6,
    shadow=2.2,
    margin_v=62,  # 字幕带 y ∈ [-3.54, -3.26]（见 common.SUBTITLE_Y）
    blur=3,
)

MIN_CAP = 3.2  # 字幕最小显示时长（秒）
GAP = 0.12  # 相邻字幕最小间隔（秒）
