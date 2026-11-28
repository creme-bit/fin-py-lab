# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import re
import html
import unicodedata

METRICS = ["营业收入", "营收", "归母净利润", "净利润", "经营现金流"]

def clean_text(raw):
    pass

def extract_yoy(text):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_raw = "<p>测试公司&amp;子公司：营收同比增长１０．５％，\n\n  净利润同比下降2%。</p>免责声明：仅供参考。\n更多内容"
_c = clean_text(_raw)
assert _c == "测试公司&子公司:营收同比增长10.5%, 净利润同比下降2%。", f"clean_text 结果不对：{_c!r}"
assert clean_text("A  B\tC  免责声明:xx") == "A B C", "英文冒号的免责声明也要删除，且要去首尾空白"
_r = extract_yoy("2024年归母净利润为5亿元，同比增长12.5%；经营现金流同比减少3%。营业收入同比上升0.8%")
assert isinstance(_r, list), "extract_yoy 应返回 list"
_d = {x["metric"]: x["pct"] for x in _r}
assert _d.get("归母净利润") == 12.5, f"归母净利润应为 +12.5，你的结果 {_r}（注意“归母净利润”不要被识别成“净利润”）"
assert _d.get("经营现金流") == -3.0, "“减少”应为负数"
assert _d.get("营业收入") == 0.8, "“上升”应为正数"
assert len(_r) == 3, f"应抽到 3 条，实际 {len(_r)}"
assert extract_yoy("净利润为3亿元。同比增长5%") == [], "跨句号的不应匹配"
print("✅ 全部检查通过")
