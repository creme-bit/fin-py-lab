"""
课程自检工具：保证网站上每一段代码都真的能跑。

做的事：
  1. courses.json 里登记的每个 Markdown 文件都存在
  2. 每个 quiz 块是合法 JSON，answer 下标在范围内
  3. demo / mimic / solution 代码块都能独立运行不报错
  4. 「solution + check」必须通过（证明参考答案正确、检查代码正确）
  5. 「challenge 骨架 + check」必须失败（证明检查代码真的在检查，而不是空跑）

用法（在项目根目录）：
    python tools/check_lessons.py            # 检查全部
    python tools/check_lessons.py u0-l2      # 只检查某一节
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import time
import traceback
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
ROOT = Path(__file__).resolve().parents[1]
FENCE = re.compile(r"^```([^\n`]*)\n(.*?)^```\s*$", re.S | re.M)


def parse_blocks(md: str):
    """返回 [(kind, code)]，kind ∈ demo/mimic/challenge/check/solution/quiz"""
    out = []
    for info, body in FENCE.findall(md):
        parts = info.strip().split()
        if not parts:
            continue
        if parts[0] == "quiz":
            out.append(("quiz", body))
        elif parts[0] == "python" and len(parts) > 1 and parts[1] in {"demo", "mimic", "challenge", "check", "solution"}:
            out.append((parts[1], body))
    return out


def show(obj, max_rows=20):  # 与网页里的 show() 行为一致的简化版
    print(obj)


def run(code: str) -> tuple[bool, str]:
    ns = {"__name__": "__main__", "show": show}
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, "<lesson>", "exec"), ns)
        return True, buf.getvalue()
    except BaseException:
        return False, buf.getvalue() + traceback.format_exc(limit=3)
    finally:
        try:
            import matplotlib.pyplot as plt
            plt.close("all")
        except Exception:
            pass


def check_lesson(lesson: dict) -> list[str]:
    errors = []
    path = ROOT / lesson["file"]
    if not path.exists():
        return [f"文件不存在: {lesson['file']}"]
    blocks = parse_blocks(path.read_text(encoding="utf-8"))
    if not any(k == "quiz" for k, _ in blocks):
        errors.append("没有 quiz 理解小问题")
    if not any(k == "challenge" for k, _ in blocks):
        errors.append("没有 challenge 手写挑战")

    last_challenge = None
    pending_check = None
    for i, (kind, code) in enumerate(blocks):
        tag = f"#{i}({kind})"
        if kind == "quiz":
            try:
                q = json.loads(code)
                assert isinstance(q["options"], list) and 0 <= q["answer"] < len(q["options"]), "answer 越界"
                assert q.get("q"), "缺少题干"
                if q.get("code"):  # “预测输出”题：真实运行代码，核对标准答案
                    ok, out = run(q["code"])
                    assert ok, f"题目代码运行失败: {out}"
                    assert out.strip() == q["options"][q["answer"]], f"标准答案与真实输出不符: {out.strip()!r}"
            except Exception as e:
                errors.append(f"{tag} quiz 格式错误: {e}")
        elif kind in ("demo", "mimic"):
            ok, msg = run(code)
            if not ok:
                errors.append(f"{tag} 运行失败:\n{msg}")
        elif kind == "challenge":
            last_challenge = code
            try:
                compile(code, "<challenge>", "exec")
            except SyntaxError as e:
                errors.append(f"{tag} 骨架有语法错误: {e}")
        elif kind == "check":
            pending_check = code
            if last_challenge is not None:
                ok, _ = run(last_challenge + "\n\n" + code)
                if ok:
                    errors.append(f"{tag} 空白骨架居然通过了检查 —— 检查代码太弱")
        elif kind == "solution":
            ok, msg = run(code)
            if not ok:
                errors.append(f"{tag} 参考答案运行失败:\n{msg}")
            elif pending_check is not None:
                ok, msg = run(code + "\n\n" + pending_check)
                if not ok:
                    errors.append(f"{tag} 参考答案没通过检查:\n{msg}")
                pending_check = None
    return errors


def main(argv):
    catalog = json.loads((ROOT / "content/courses.json").read_text(encoding="utf-8"))
    only = set(argv[1:])
    total_err = 0
    for unit in catalog["units"]:
        for lesson in unit["lessons"]:
            if only and lesson["id"] not in only:
                continue
            t0 = time.time()
            errs = check_lesson(lesson)
            mark = "✅" if not errs else "❌"
            print(f"{mark} {lesson['id']:<7} {lesson['title']}  ({time.time() - t0:.1f}s)")
            for e in errs:
                print("    - " + e.replace("\n", "\n      "))
            total_err += len(errs)
    print("\n全部通过 🎉" if total_err == 0 else f"\n共 {total_err} 个问题")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
