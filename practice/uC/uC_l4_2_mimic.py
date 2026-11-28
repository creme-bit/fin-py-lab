# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import re
import numpy as np

KB = [
    {"text": "2024年不良贷款率为1.08%，较年初下降0.04个百分点。", "year": 2024, "section": "资产质量"},
    {"text": "2023年不良贷款率为1.12%，拨备覆盖率为263.2%。", "year": 2023, "section": "资产质量"},
    {"text": "2024年科技投入86.4亿元，占营业收入的6.7%。", "year": 2024, "section": "金融科技"},
]

def bigrams(text):
    s = re.sub(r"[^\w]", "", text)
    return set(s[i:i + 2] for i in range(len(s) - 1))

def retrieve(question, docs, k=1, year=None):
    # TODO 1：如果给了 year，先只保留该年份的文档（元数据过滤）
    cands = docs
    scores = [len(bigrams(question) & bigrams(d["text"])) for d in cands]
    return [cands[i] for i in np.argsort(scores)[::-1][:k]]

def build_prompt(question, chunks):
    # TODO 2：在每块前面加上来源信息，例如 "[1]（2024年·资产质量）……"
    ctx = "\n".join(f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1))
    return f"只根据资料回答并标注引用。\n资料：\n{ctx}\n问题：{question}"

print(build_prompt("不良贷款率是多少？", retrieve("不良贷款率是多少？", KB, k=2)))
print()
print(build_prompt("2023年不良贷款率是多少？", retrieve("不良贷款率是多少？", KB, k=1, year=2023)))
