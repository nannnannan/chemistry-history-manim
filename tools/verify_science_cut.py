# -*- coding: utf-8 -*-
"""verify_science_cut.py — 科普版成片验收（双歌曲分段版）：时长 / 字幕 / 卡点抽帧。

用法：
    .venv\\Scripts\\python.exe tools\verify_science_cut.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from ffmpeg_path import FFMPEG  # 跨平台解析（CHEM_FFMPEG → .venv → PATH）
sys.path.insert(0, str(ROOT / "tools"))
import v3_config as C  # noqa: E402
from make_science_cut import build_captions, build_plan, resolve_part_media  # noqa: E402

FILM = C.OUT
CHECK = C.BUILD / "check"
PARTS = C.PARTS
TRIM_MAP = C.TRIM_MAP


def probe(path: Path) -> str:
    proc = subprocess.run([str(FFMPEG), "-hide_banner", "-i", str(path)], capture_output=True, text=True, errors="ignore")
    return "\n".join(l for l in proc.stderr.splitlines() if "Duration" in l or "Stream" in l)


def grab(t: float, out: Path) -> None:
    subprocess.run([str(FFMPEG), "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}",
                    "-i", str(FILM), "-frames:v", "1", str(out)], check=True)


def main() -> None:
    if not FILM.exists():
        raise SystemExit(f"成片不存在：{FILM}")
    print("== 成片信息 ==")
    print(probe(FILM))

    trim_map = json.loads(TRIM_MAP.read_text(encoding="utf-8"))
    CHECK.mkdir(parents=True, exist_ok=True)

    offset = 0.0
    for part in PARTS:
        if not part["acts"]:
            continue
        grid = json.loads(resolve_part_media(part)[1].read_text(encoding="utf-8"))
        plan = build_plan(part, grid, trim_map)
        print(f"\n== [{part['name']}] 高光卡点抽帧 ==")
        for p in plan:
            out = CHECK / f"v2_hl_{p['key']}.png"
            grab(p["hl_at"] + offset, out)
            print(f"  {p['key']:8} {p['hl_at'] + offset:7.2f}s  {p['hl_name']}  → {out.name}")
        caps = build_captions(plan, part["captions"], trim_map, offset, 2.6 if offset == 0.0 else -1.0)
        print(f"== [{part['name']}] 字幕抽查 ==")
        for i, (a, b, text, key) in enumerate(caps):
            mid = (a + b) / 2.0
            out = CHECK / f"v2_cap_{part['name']}_{i:02d}.png"
            grab(mid, out)
            print(f"  {key:8} {mid:7.2f}s ({b - a:4.1f}s)  {text}")
        offset += plan[-1]["end"] - plan[0]["start"]

    print("\n联系表：")
    subprocess.run([sys.executable, str(ROOT / "tools" / "contact_sheet.py"),
                    str(FILM), str(CHECK / "v2_sheet.png"), "6", "4", "480"], check=True)


if __name__ == "__main__":
    main()
