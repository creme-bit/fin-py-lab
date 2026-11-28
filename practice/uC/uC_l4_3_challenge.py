# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import re

def build_rag_prompt(question, chunks):
    pass

def verify_answer(answer, chunks):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_chunks = ["不良贷款率为1.08%，拨备覆盖率为268.4%。", "科技投入86.4亿元，占营业收入的6.7%。"]
_p = build_rag_prompt("科技投入多少？", _chunks)
assert isinstance(_p, str), "build_rag_prompt 应返回字符串"
_lines = _p.splitlines()
assert "[1] " + _chunks[0] in _lines and "[2] " + _chunks[1] in _lines, "每个块应单独一行，格式为 “[编号] 内容”"
assert _p.index("[1] ") < _p.index("[2] "), "块应按顺序编号"
assert "科技投入多少？" in _p and "资料中未提及" in _p, "应包含问题和拒答规则"
_v = verify_answer("科技投入为86.4亿元[2]，占比6.7%[2]。", _chunks)
assert _v == {"citations": [2], "valid": True, "problems": []}, f"正确答案应通过：{_v}"
_v = verify_answer("不良贷款率为1.8%[1]。", _chunks)
assert _v["valid"] is False and "数字无出处: 1.8" in _v["problems"], f"1.8 不在资料中，应被发现：{_v}"
_v = verify_answer("科技投入86.4亿元。", _chunks)
assert _v["valid"] is False and "缺少引用" in _v["problems"], f"没有引用应报错：{_v}"
_v = verify_answer("拨备覆盖率为268.4%[1][3]。", _chunks)
assert _v["citations"] == [1, 3] and "引用越界: 3" in _v["problems"], f"越界引用应报错：{_v}"
_v = verify_answer("不良贷款率为1.08%[2]。", _chunks)
assert _v["valid"] is False and "数字无出处: 1.08" in _v["problems"], "数字必须出现在“被引用的”块里，而不是任意块"
assert verify_answer("资料中未提及。", _chunks)["valid"] is True, "拒答应视为合法"
print("✅ 全部检查通过")
