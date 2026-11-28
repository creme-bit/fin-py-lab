# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import re
import html
import unicodedata

raw_news = [
    "<p>【星河科技】公司公告：2024年营业收入同比增长１２．５％，净利润同比增长８．３％。</p>免责声明：本文仅供参考，不构成投资建议。",
    "<div>星河科技&nbsp;2024年营业收入同比增长12.5%，净利润同比增长8.3%。</div>",
    "蓝海银行 三季度   不良贷款率较年初下降0.05个百分点，\n 归母净利润同比下降3.2%，拨备覆盖率保持稳定。",
    "<b>远航物流</b>受需求疲软影响，营收同比减少15%，公司下调全年业绩指引，股价大跌。",
]

def clean_text(s):
    s = html.unescape(s)                         # &nbsp; → 空格
    s = re.sub(r"<[^>]+>", "", s)                # 去 HTML 标签
    s = unicodedata.normalize("NFKC", s)         # 全角数字/字母/符号 → 半角
    s = re.sub(r"免责声明[:：].*$", "", s, flags=re.S)   # 去掉免责声明及其后内容
    s = re.sub(r"\s+", " ", s).strip()           # 空白规整
    return s

cleaned = [clean_text(s) for s in raw_news]
for s in cleaned:
    print("•", s)

# 去重：去掉标点和空格后比较（转载稿常只差几个符号）
def norm_key(s):
    return re.sub(r"[\W_]+", "", s)
seen, unique = set(), []
for s in cleaned:
    k = norm_key(s.replace("【星河科技】公司公告:", "星河科技"))   # 演示用：去掉来源前缀再比较
    if k not in seen:
        seen.add(k); unique.append(s)
print(f"\n去重前 {len(cleaned)} 条 → 去重后 {len(unique)} 条")

# 抽取 “指标 + 同比 + 方向 + 百分比”
pattern = re.compile(r"(营业收入|营收|净利润|归母净利润)[^。；]*?同比(增长|上升|下降|减少)(\d+(?:\.\d+)?)%")
for s in unique:
    for metric, direction, pct in pattern.findall(s):
        val = float(pct) * (1 if direction in ("增长", "上升") else -1)
        print(f"  {metric:<6} {val:+.1f}%   ← {s[:16]}…")

# 关键词情绪基线：数正面词和负面词
POS = ["增长", "上升", "超预期", "稳定", "上调"]
NEG = ["下降", "减少", "疲软", "下调", "大跌", "亏损"]
for s in unique:
    score = sum(s.count(w) for w in POS) - sum(s.count(w) for w in NEG)
    print(f"情绪分 {score:+d} | {s[:28]}…")
print("\n问题：“不良贷款率下降”其实是好事，但关键词法把它算成了负面 → 这就是下一节要用大模型的原因")
