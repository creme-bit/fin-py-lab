"""
把网站课程里的代码导出为本地练习文件，方便在 VS Code / PyCharm / JupyterLab 中学习。

生成：
  practice/<单元>/<课程id>_1_demo.py        示例代码（可能有多个，按顺序编号）
  practice/<单元>/<课程id>_2_mimic.py       仿写练习
  practice/<单元>/<课程id>_3_challenge.py   手写挑战骨架 + 自动检查（写完直接 python 运行）
  notebooks/<课程id>.ipynb                  整节课的 Notebook（讲解 + 全部代码，参考答案除外）

用法（项目根目录）：
    python tools/export_practice.py
说明：参考答案不会导出到挑战文件里，避免“顺手一看”。需要时回网站展开查看。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_lessons import FENCE  # noqa: E402

PRELUDE = '''# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print
'''


def split_markdown(md: str):
    """按代码块切分，返回 [("md", text) | (kind, code)]"""
    parts, pos = [], 0
    for m in FENCE.finditer(md):
        if m.start() > pos:
            parts.append(("md", md[pos:m.start()]))
        info = m.group(1).strip().split()
        if info and info[0] == "quiz":
            kind = "quiz"
        elif len(info) > 1 and info[0] == "python":
            kind = info[1]
        else:
            kind = "md"
        parts.append((kind, m.group(2) if kind != "md" else m.group(0)))
        pos = m.end()
    parts.append(("md", md[pos:]))
    return parts


def quiz_to_md(code: str) -> str:
    q = json.loads(code)
    opts = "\n".join(f"- {chr(65 + i)}. {o}" for i, o in enumerate(q["options"]))
    code = f"\n```python\n{q['code']}\n```\n" if q.get("code") else ""
    return f"**🧠 理解验证**：{q['q']}\n{code}\n{opts}\n\n<details><summary>答案</summary>\n\n{chr(65 + q['answer'])}。{q.get('explain', '')}\n\n</details>\n"


def nb_cell(kind: str, text: str):
    src = text.rstrip("\n").splitlines(keepends=True)
    if kind == "markdown":
        return {"cell_type": "markdown", "metadata": {}, "source": src}
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": src}


def export_lesson(unit_id: str, lesson: dict):
    md = (ROOT / lesson["file"]).read_text(encoding="utf-8")
    parts = split_markdown(md)
    lid = lesson["id"].replace("-", "_")
    out_dir = ROOT / "practice" / unit_id
    out_dir.mkdir(parents=True, exist_ok=True)

    counters: dict[str, int] = {}
    cells = [nb_cell("markdown", f"# {lesson['title']}\n\n> 网站同名课程的 Notebook 版本。参考答案请回网站查看。\n"),
             nb_cell("code", PRELUDE)]
    last_challenge_file = None
    for kind, text in parts:
        if kind == "md":
            if text.strip():
                cells.append(nb_cell("markdown", text.strip()))
        elif kind == "quiz":
            cells.append(nb_cell("markdown", quiz_to_md(text)))
        elif kind in ("demo", "mimic", "challenge"):
            counters[kind] = counters.get(kind, 0) + 1
            order = {"demo": 1, "mimic": 2, "challenge": 3}[kind]
            suffix = "" if counters[kind] == 1 else f"_{counters[kind]}"
            path = out_dir / f"{lid}_{order}_{kind}{suffix}.py"
            path.write_text(PRELUDE + "\n" + text, encoding="utf-8")
            if kind == "challenge":
                last_challenge_file = path
            title = {"demo": "📖 示例代码", "mimic": "✍️ 仿写练习", "challenge": "🔥 手写挑战"}[kind]
            cells.append(nb_cell("markdown", f"#### {title}"))
            cells.append(nb_cell("code", text))
        elif kind == "check":
            if last_challenge_file is not None:
                with last_challenge_file.open("a", encoding="utf-8") as f:
                    f.write("\n\n# ===== 自动检查：写完上面的函数后直接运行本文件 =====\n" + text)
            cells.append(nb_cell("markdown", "#### 🧪 自动检查（先完成上面的挑战再运行）"))
            cells.append(nb_cell("code", text))
        # solution: 故意不导出

    for i, c in enumerate(cells):
        c["id"] = f"{lid}-{i:03d}"   # nbformat 4.5 要求每个 cell 有 id
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                       "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    nb_dir = ROOT / "notebooks"
    nb_dir.mkdir(exist_ok=True)
    (nb_dir / f"{lesson['id']}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    catalog = json.loads((ROOT / "content/courses.json").read_text(encoding="utf-8"))
    n = 0
    for unit in catalog["units"]:
        for lesson in unit["lessons"]:
            export_lesson(unit["id"], lesson)
            n += 1
    print(f"✅ 已导出 {n} 节课 → practice/ 与 notebooks/")


if __name__ == "__main__":
    main()
