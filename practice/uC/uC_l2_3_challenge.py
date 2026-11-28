# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import json
import re

def parse_llm_json(text):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_ok = [
    ('{"sentiment": "正面", "score": 0.6, "reason": "利润增长"}', ("正面", 0.6, "利润增长")),
    ('好的：\n```json\n{"sentiment": "负面", "score": "-0.4", "reason": "下滑"}\n```\n希望有帮助', ("负面", -0.4, "下滑")),
    ('```\n{"sentiment": "中性", "score": 0}\n```', ("中性", 0.0, "")),
    ('分析：{"sentiment": "正面", "score": 1, "reason": "超预期", "extra": 1} 以上。', ("正面", 1.0, "超预期")),
]
for _t, (_s, _sc, _r) in _ok:
    _o = parse_llm_json(_t)
    assert isinstance(_o, dict), "应返回 dict"
    assert set(_o) == {"sentiment", "score", "reason"}, f"只应包含三个键：{_o}"
    assert _o["sentiment"] == _s and _o["score"] == _sc and isinstance(_o["score"], float) and _o["reason"] == _r, f"解析结果不对：{_t!r} → {_o}"
_bad = ["没有 JSON", '{"sentiment": "积极", "score": 0.5}', '{"sentiment": "正面", "score": 3}',
        '{"sentiment": "正面", "score": "高"}', '{"sentiment": "正面", score: 0.5}']
for _t in _bad:
    try:
        parse_llm_json(_t)
    except ValueError:
        continue
    raise AssertionError(f"应该对这个输入 raise ValueError：{_t!r}")
print("✅ 全部检查通过")
