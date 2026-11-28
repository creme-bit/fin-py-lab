# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import re
import unicodedata

texts = [
    "光明证券：2024年上半年经纪业务收入同比增长２０．１％，自营业务收入同比下降5.5%。",
    "（来源：某财经网）海川制药研发投入达到12.3亿元，净利润同比增长30%。 点击查看更多>>",
]

def clean(s):
    s = unicodedata.normalize("NFKC", s)
    # TODO 1：删除括号里的来源说明，例如 “(来源:某财经网)”（提示：NFKC 后括号和冒号都变成了半角）
    # TODO 2：删除 “点击查看更多>>” 这类尾巴
    return re.sub(r"\s+", " ", s).strip()

# TODO 3：把 “经纪业务收入|自营业务收入” 也加入指标列表
pattern = re.compile(r"(营业收入|净利润)[^。;]*?同比(增长|下降)(\d+(?:\.\d+)?)%")
for t in texts:
    c = clean(t)
    print(c)
    print("   抽取:", pattern.findall(c))

# TODO 4（选做）：写一个正则抽取 “xx达到12.3亿元” 里的金额
