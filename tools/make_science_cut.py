# -*- coding: utf-8 -*-
"""make_science_cut.py — 《化学之美》科普版剪辑（双歌曲分段）。

流程
  1. 读入 trim_map.json（原片时间 → 精简片段时间，静态凝视段已被压缩）
  2. 每一段（Part）有自己的配乐与节拍网格：幕边界必须落在该曲的拍点上（脚本强制校验）
  3. 每一幕切成两段分别提速，使"高光时刻"精确落在拍点，且前后速度因子尽量一致
  4. 字幕：原片时间 → 精简时间 → 配乐时间（两级映射），保证最小可读时长
  5. 逐段提速 → 拼接 → 烧字幕 → 混入（两首歌首尾相接的）音轨

用法：
    .venv\\Scripts\\python.exe tools\\make_science_cut.py --dry-run     # 只打印卡点方案与字幕表
    .venv\\Scripts\\python.exe tools\\make_science_cut.py               # 生成成片
    .venv\\Scripts\\python.exe tools\\make_science_cut.py --final-only [--redo act1,act3]
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan_utils import auto_boundaries  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = ROOT / ".venv" / "Scripts" / "ffmpeg.exe"
EDIT = ROOT / "output" / "edit"
TRIM_DIR = EDIT / "trimmed"
TRIM_MAP = EDIT / "trim_map.json"
OUT = ROOT / "output" / "beauty_of_chemistry_science_v2_1080p60.mp4"

MIN_CAP = 3.2      # 字幕最小显示时长（秒）
GAP = 0.12         # 相邻字幕最小间隔（秒）

# ── 分段配置：每段一首歌、一张节拍网格、一组幕与字幕 ─────────────────────────
# 幕：key=精简片段名；start/end=该曲时间轴上的幕边界（必须落在拍点上）；hl_orig=高光时刻（原片秒）
PARTS = [
    dict(
        name="part1",
        song="output/audio/cici_cut.mp3",
        grid="output/audio/cici_cut_grid.json",
        acts=[
            dict(key="act0", start=0.00, end=13.60, hl_orig=10.70, hl_name="微光凝聚为物质微粒"),
            dict(key="act1", start=13.60, end=45.60, hl_orig=35.00, hl_name="Atomos 光球点亮"),
            dict(key="act2", start=45.60, end=68.00, hl_orig=8.70, hl_name="2H₂+O₂→2H₂O 重组完成"),
            dict(key="act3", start=68.00, end=93.60, hl_orig=15.70, hl_name="类铝/类硅空位被填补"),
            dict(key="act4", start=93.60, end=132.00, hl_orig=8.20, hl_name="阴极射线命中荧光屏"),
            dict(key="act5", start=132.00, end=160.80, hl_orig=8.70, hl_name="原子核反冲闪光"),
            dict(key="act6", start=160.80, end=190.71, hl_orig=22.90, hl_name="Hα 光子点亮谱线"),
        ],
        captions=[
            ("act0", 0.8, 13.0, "公元前5世纪，人类面对万物，一无所知"),
            ("act0", 13.4, 29.6, "但追问已经开始：万物由什么组成？"),
            ("act1", 0.9, 12.5, "柏拉图猜想：万物由火、土、气、水四种元素构成"),
            ("act1", 12.8, 22.5, "每种元素对应一种正多面体——最早的几何原子论"),
            ("act1", 32.5, 47.5, "德谟克利特猜想：物质由不可再分的“原子”组成"),
            ("act2", 0.8, 15.2, "1661年波义耳提出“元素”概念；拉瓦锡发现质量守恒"),
            ("act2", 17.6, 32.2, "1803年，道尔顿把原子变成可计算的实心小球"),
            ("act3", 0.8, 20.0, "1869年，门捷列夫在 63 种元素中寻找秩序"),
            ("act3", 20.5, 29.5, "他发现性质周期性重复，并大胆预言未知元素"),
            ("act4", 0.8, 15.5, "1897年，汤姆孙发现阴极射线在电场中偏转"),
            ("act4", 15.8, 29.5, "原子里还有更小的微粒——电子"),
            ("act4", 35.5, 47.0, "不可再分的原子，被劈开了"),
            ("act5", 0.8, 16.5, "1911年，卢瑟福用α粒子轰击金箔：绝大多数粒子直接穿过"),
            ("act5", 16.8, 24.5, "极少数被大角度反弹：中心藏着一个致密的核"),
            ("act5", 25.0, 39.5, "但经典物理无法解释：电子为何不坠入原子核？"),
            ("act6", 0.8, 17.5, "1913年，玻尔提出量子化轨道：电子只能处在分立的能级上"),
            ("act6", 18.0, 33.0, "电子跃迁释放光子，氢原子光谱被精确解释"),
        ],
    ),
    dict(
        name="part2",
        song="output/audio/mingyue.mp3",
        grid="output/audio/mingyue_grid.json",
        auto=True,  # 幕边界由动态规划自动排布（切点取小节线，倍率最均匀）
        acts=[
            dict(key="act7a", hl_orig=11.20, hl_name="n=3 驻波闭合"),
            dict(key="act7b", hl_orig=17.60, hl_name="3d_z² 环腰哑铃成形"),
            dict(key="lewis", hl_orig=10.60, hl_name="电子配对落定"),
            dict(key="vb", hl_orig=9.00, hl_name="电子配对成 σ 键"),
            dict(key="mo", hl_orig=20.50, hl_name="O₂ 键级 2 与顺磁性"),
            dict(key="act8a", hl_orig=21.10, hl_name="共价键形成"),
            dict(key="hyb", hl_orig=9.50, hl_name="三个键角显现"),
            dict(key="act8b", hl_orig=17.30, hl_name="金色正四面体浮现"),
        ],
        captions=[
            ("act7a", 0.8, 6.5, "德布罗意：电子也是波"),
            ("act7a", 6.8, 23.0, "只有整数个波长才能首尾相接——轨道被“锁定”"),
            ("act7a", 23.5, 39.5, "1926年，薛定谔建立波函数方程：电子是概率分布"),
            ("act7b", 0.8, 14.0, "波函数的平方给出概率：电子是概率云"),
            ("act7b", 14.2, 21.0, "1s 球对称 → 2p 哑铃形 → 3d 环腰"),
            ("lewis", 0.8, 10.4, "1916年，Lewis：原子通过共用电子对达到八隅体"),
            ("lewis", 10.6, 26.0, "共用电子对就是共价键——化学键第一次有了清晰的图像"),
            ("vb", 0.8, 13.6, "1927年，Heitler 与 London：电子配对、轨道最大重叠"),
            ("vb", 14.0, 26.4, "σ 键头碰头、π 键肩并肩——双键是 1σ + 1π"),
            ("mo", 0.8, 10.2, "分子轨道理论：原子轨道组合成成键与反键轨道"),
            ("mo", 10.6, 22.0, "键级 =（成键电子 − 反键电子）/ 2：H₂ 为 1，He₂ 不存在，O₂ 为 2"),
            ("mo", 22.4, 26.6, "电子不再属于某个原子——苯的 π 电子离域在整环上"),
            ("act8a", 0.8, 27.5, "两个氢原子靠近，电子云交叠：相长叠加形成共价键"),
            ("act8a", 28.0, 40.0, "相消叠加则形成反键：核间出现节面"),
            ("hyb", 0.8, 9.3, "1931年，Pauling：s 与 p 轨道杂化"),
            ("hyb", 9.5, 22.4, "sp 直线 180°、sp² 平面三角 120°、sp³ 正四面体 109.5°"),
            ("act8b", 0.8, 20.5, "1927年量子力学解释化学键：碳 sp³ 杂化，键角 109.5°"),
            ("act8b", 20.8, 36.0, "我们无法直接看见微观世界，只能一点点逼近真理"),
            ("act8b", 36.2, 47.0, "从哲思几何到量子几何：2500年的追问有了答案"),
        ],
    ),
]

TITLE = (0.20, 2.60, "《化学之美》· 万物由什么组成？")


def ass_time(t: float) -> str:
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    if proc.returncode != 0:
        raise SystemExit("ffmpeg 失败：\n" + proc.stderr[-3000:])


def probe_duration(path: Path) -> float:
    proc = subprocess.run([str(FFMPEG), "-hide_banner", "-i", str(path)], capture_output=True, text=True, errors="ignore")
    import re
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not m:
        raise SystemExit(f"无法解析时长：{path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def map_trim(segments, t: float) -> float:
    """原片时间 → 精简片段时间（静态段被压缩后的时间轴）。"""
    out = 0.0
    for a, b in segments:
        if t <= a:
            return out
        if t <= b:
            return out + (t - a)
        out += b - a
    return out


def build_plan(part: dict, grid: dict, trim_map: dict) -> list[dict]:
    beats = grid["beats"]
    downbeats = set(round(b, 2) for b in grid["downbeats"])

    if part.get("auto"):
        durs = [float(trim_map[a["key"]]["trimmed_duration"]) for a in part["acts"]]
        song_len = probe_duration(ROOT / part["song"])
        bounds = auto_boundaries(durs, grid["downbeats"], song_len, part["acts"][0].get("start", 0.0))
        for act, b0, b1 in zip(part["acts"], bounds[:-1], bounds[1:]):
            act["start"], act["end"] = round(b0, 2), round(b1, 2)
        print("[%s] 自动排幕边界：%s" % (part["name"], ", ".join("%.2f" % b for b in bounds)))

    off_grid = []
    for act in part["acts"][:-1]:
        for label, x in (("start", act["start"]), ("end", act["end"])):
            if x == 0.0:
                continue
            nearest = min(beats, key=lambda b: abs(b - x))
            if abs(nearest - x) > 0.02:
                off_grid.append(f"{act['key']}.{label}={x} 偏离最近拍点 {nearest:.2f} 达 {x - nearest:+.2f}s")
    if off_grid:
        raise SystemExit(f"[{part['name']}] 幕边界不在节拍网格上：\n  " + "\n  ".join(off_grid))

    plan = []
    for act in part["acts"]:
        tm = trim_map[act["key"]]
        dur = float(tm["trimmed_duration"])
        hl = map_trim(tm["keep_segments"], act["hl_orig"])
        span = act["end"] - act["start"]
        f_avg = dur / span
        target = act["start"] + hl / f_avg
        hl_at = min(beats, key=lambda b: abs(b - target))
        # 高光优先落在强拍：若最近的强拍使前后速度差 ≤10%，就取强拍
        down = min(grid["downbeats"], key=lambda b: abs(b - target))
        if down != hl_at and act["start"] < down < act["end"]:
            f1d = hl / (down - act["start"])
            f2d = (dur - hl) / (act["end"] - down)
            if max(f1d, f2d) / min(f1d, f2d) <= 1.10:
                hl_at = down
        f1 = hl / (hl_at - act["start"])
        f2 = (dur - hl) / (act["end"] - hl_at)
        plan.append(dict(act, dur=dur, hl=hl, span=span, f_avg=f_avg, hl_at=hl_at, f1=f1, f2=f2,
                         on_downbeat=round(act["start"], 2) in downbeats or act["start"] == 0.0,
                         hl_on_downbeat=round(hl_at, 2) in downbeats))
    return plan


def map_time(p: dict, tt: float) -> float:
    if tt <= p["hl"]:
        return p["start"] + tt / p["f1"]
    return p["hl_at"] + (tt - p["hl"]) / p["f2"]


def build_captions(plan: list[dict], captions: list, trim_map: dict, offset: float, title_end: float) -> list[list]:
    by_key = {p["key"]: p for p in plan}
    caps = []
    for key, cs, ce, text in captions:
        p = by_key[key]
        segs = trim_map[key]["keep_segments"]
        a = map_time(p, map_trim(segs, cs))
        b = map_time(p, map_trim(segs, ce))
        caps.append([a + offset, b + offset, text, key])
    caps.sort(key=lambda c: c[0])
    if caps and caps[0][0] < title_end + 0.2:
        caps[0][0] = title_end + 0.2
    for i, cap in enumerate(caps):
        if cap[1] - cap[0] < MIN_CAP:
            cap[1] = cap[0] + MIN_CAP
        if i + 1 < len(caps):
            nxt = caps[i + 1]
            if nxt[0] < cap[1] + GAP:
                shift = cap[1] + GAP - nxt[0]
                nxt[0] += shift
                nxt[1] += shift
    return caps


def write_ass(all_caps: list[list], endcard: tuple, path: Path) -> None:
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Noto Sans SC,40,&H00FFFFFF,&H000000FF,&H78000000,&H78000000,0,0,0,0,100,100,1.5,0,3,8,0,8,80,80,134,1
Style: Title,Noto Serif SC,62,&H00FFFFFF,&H000000FF,&H96000000,&H96000000,1,0,0,0,100,100,3,0,3,14,0,5,80,80,0,1
Style: End,Noto Serif SC,54,&H00FFFFFF,&H000000FF,&H96000000,&H96000000,1,0,0,0,100,100,4,0,3,12,0,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    a, b, text = TITLE
    lines.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},Title,,0,0,0,,{{\\an5\\pos(960,720)\\fad(400,400)}}{text}")
    for a, b, text, _ in all_caps:
        lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Caption,,0,0,0,,{{\\fad(220,220)}}{text}")
    a, b, text = endcard
    lines.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},End,,0,0,0,,{{\\an5\\pos(960,540)\\fad(600,400)}}{text}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8-sig")


def main() -> None:
    dry = "--dry-run" in sys.argv
    final_only = "--final-only" in sys.argv
    redo = set()
    for i, arg in enumerate(sys.argv):
        if arg == "--redo" and i + 1 < len(sys.argv):
            redo = set(sys.argv[i + 1].split(","))

    trim_map = json.loads(TRIM_MAP.read_text(encoding="utf-8"))
    EDIT.mkdir(parents=True, exist_ok=True)

    offset = 0.0
    plans = []
    all_caps = []
    for part in PARTS:
        if not part["acts"]:
            continue
        grid = json.loads((ROOT / part["grid"]).read_text(encoding="utf-8"))
        plan = build_plan(part, grid, trim_map)
        plans.append((part, plan))
        total = sum(p["dur"] for p in plan)
        span = plan[-1]["end"] - plan[0]["start"]
        print(f"\n[{part['name']}] {part['song']}  {grid['bpm']:.3f} BPM，拍长 {grid['beat_period']:.4f} s，小节 {grid['bar']:.4f} s")
        print(f"{'幕':8} {'精简后':>7} {'配乐区间':>16} {'高光@拍点':>9} {'f1':>6} {'f2':>6} {'f平均':>6}  切点/高光  高光")
        for p in plan:
            print(f"{p['key']:8} {p['dur']:7.2f} {p['start']:7.2f}→{p['end']:7.2f} {p['hl_at']:9.2f} "
                  f"{p['f1']:6.3f} {p['f2']:6.3f} {p['f_avg']:6.3f}  "
                  f"{'强拍' if p['on_downbeat'] else '拍点'}/{'强拍' if p['hl_on_downbeat'] else '拍点'}  {p['hl_name']}")
        print(f"精简后 {total:.2f} s → 本段 {span:.2f} s（平均提速 {total / span:.3f}×），片内起点 {offset:.2f} s")
        caps = build_captions(plan, part["captions"], trim_map, offset, TITLE[1] if offset == 0.0 else -1.0)
        all_caps.extend(caps)
        offset += span

    total_len = offset
    endcard = (total_len - 2.70, total_len - 0.05, "化学之美 · 完")
    if all_caps and all_caps[-1][1] > endcard[0] - 0.3:
        all_caps[-1][1] = endcard[0] - 0.3
    ass_path = EDIT / "captions_v2.ass"
    write_ass(all_caps, endcard, ass_path)
    print(f"\n字幕 {len(all_caps)} 条 → {ass_path.name}；全片 {total_len:.2f} s")
    for a, b, text, key in all_caps:
        print(f"  {a:7.2f}–{b:7.2f} ({b - a:4.1f}s) [{key}] {text}")

    if dry:
        return

    # 1) 逐幕提速
    part_files = []
    for part, plan in plans:
        clips = []
        for p in plan:
            src = TRIM_DIR / f"{p['key']}_trim.mp4"
            out = EDIT / f"{p['key']}_v2.mp4"
            if final_only and out.exists() and p["key"] not in redo:
                clips.append(out)
                continue
            flt = (
                f"[0:v]trim=start=0:end={p['hl']:.4f},setpts=(PTS-STARTPTS)/{p['f1']:.6f}[a];"
                f"[0:v]trim=start={p['hl']:.4f}:end={p['dur']:.4f},setpts=(PTS-STARTPTS)/{p['f2']:.6f}[b];"
                f"[a][b]concat=n=2:v=1:a=0,fps=60[v]"
            )
            run([str(FFMPEG), "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
                 "-filter_complex", flt, "-map", "[v]", "-an",
                 "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", str(out)])
            clips.append(out)
            print(f"  提速完成 {p['key']}")
        list_file = EDIT / f"concat_{part['name']}.txt"
        list_file.write_text("\n".join("file '" + str(c).replace("\\", "/") + "'" for c in clips) + "\n", encoding="utf-8")
        part_file = EDIT / f"{part['name']}_video.mp4"
        run([str(FFMPEG), "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0",
             "-i", str(list_file), "-c", "copy", str(part_file)])
        part_files.append(part_file)

    # 2) 两首歌首尾相接
    songs = [ROOT / part["song"] for part, _ in plans]
    audio = EDIT / "audio_v2.m4a"
    if len(songs) == 1:
        audio = songs[0]
    else:
        inputs = []
        for s in songs:
            inputs += ["-i", str(s)]
        flt = "".join(f"[{i}:a]" for i in range(len(songs))) + f"concat=n={len(songs)}:v=0:a=1[a]"
        run([str(FFMPEG), "-y", "-hide_banner", "-loglevel", "error", *inputs,
             "-filter_complex", flt, "-map", "[a]", "-c:a", "aac", "-b:a", "192k", str(audio)])

    # 3) 拼接两段 + 烧字幕 + 混音
    list_file = EDIT / "concat_parts.txt"
    list_file.write_text("\n".join("file '" + str(c).replace("\\", "/") + "'" for c in part_files) + "\n", encoding="utf-8")
    ass_rel = ass_path.relative_to(ROOT).as_posix()
    fade_start = total_len - 1.8
    run([str(FFMPEG), "-y", "-hide_banner", "-loglevel", "error",
         "-f", "concat", "-safe", "0", "-i", str(list_file),
         "-i", str(audio),
         "-filter_complex", f"[0:v]ass={ass_rel}[v];[1:a]afade=t=out:st={fade_start:.2f}:d=1.8[a]",
         "-map", "[v]", "-map", "[a]",
         "-t", f"{total_len:.2f}", "-r", "60",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)])
    print(f"成片 → {OUT}")


if __name__ == "__main__":
    main()
