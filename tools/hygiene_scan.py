# -*- coding: utf-8 -*-
"""hygiene_scan.py — 交付代码合规扫描（开发期 / 交付前自检）。

检查项：
  1. 每个分幕文件可编译（语法正确）
  2. 文件顶部 docstring 存在且包含 Soundtrack Cue（配乐情绪与节拍建议）
  3. 不含 TODO / “其余代码同上” 等省略写法
  4. Tex / MathTex / formula / inscription / chem 的字符串字面量里没有中文或全角字符（红线）
  5. 3D 场景类继承 ThreeDScene、2D 场景类继承 Scene（2D/3D 严格分离）

用法：
    .venv\\Scripts\\python.exe tools\\hygiene_scan.py
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\u3400-\u4dbf]")
PLACEHOLDER = re.compile(r"TODO|其余代码同上|其余同上|省略")
TEX_CALL = re.compile(
    r"(?:MathTex|Tex|formula|inscription|chem|chem_inscription)\(\s*r?([\"'])(.*?)\1",
    re.DOTALL,
)


def scan(path: Path) -> list[str]:
    problems: list[str] = []
    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"语法错误：{exc}"]

    doc = ast.get_docstring(tree) or ""
    if not doc:
        problems.append("缺少文件顶部 docstring")
    elif "Soundtrack Cue" not in doc:
        problems.append("docstring 缺少 Soundtrack Cue（配乐情绪与节拍建议）")

    for match in PLACEHOLDER.finditer(source):
        problems.append(f"出现省略写法：{match.group(0)!r}")

    for match in TEX_CALL.finditer(source):
        if CJK.search(match.group(2)):
            problems.append(f"Tex/MathTex 字面量含中文：{match.group(2)[:40]!r}")

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            bases = [ast.unparse(base) for base in node.bases]
            if not bases:
                continue
            is_3d = any("ThreeDScene" in base for base in bases)
            is_2d = any(base.endswith("Scene") and "ThreeD" not in base for base in bases)
            if not (is_3d or is_2d):
                problems.append(f"类 {node.name} 未继承 Scene / ThreeDScene：{bases}")
    return problems


def main() -> int:
    files = sorted(ROOT.glob("act*.py"))
    if not files:
        print("未找到 act*.py")
        return 1
    failed = 0
    for path in files:
        problems = scan(path)
        status = "OK" if not problems else "FAIL"
        print(f"[{status}] {path.name}")
        for problem in problems:
            print(f"        - {problem}")
        failed += bool(problems)
    print(f"\n扫描 {len(files)} 个分幕文件，问题 {failed} 个")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
