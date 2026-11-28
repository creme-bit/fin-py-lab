# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import re
import numpy as np

# —— 虚构的银行年报摘要，作为知识库 ——
KB = [
    "经营概况：2024年，星河银行实现营业收入1286.5亿元，同比增长4.2%；归属于母公司股东的净利润412.3亿元，同比增长6.1%。净息差为1.85%，较上年下降0.12个百分点，主要受贷款市场报价利率下调影响。",
    "资产质量：截至2024年末，不良贷款余额为215.7亿元，不良贷款率为1.08%，较年初下降0.04个百分点；拨备覆盖率为268.4%，较年初提高5.2个百分点。",
    "资本管理：核心一级资本充足率为10.86%，一级资本充足率为12.15%，资本充足率为15.02%，均满足监管要求。",
    "零售业务：零售客户数达到1.62亿户，个人存款余额2.35万亿元，同比增长9.8%。信用卡不良率上升至2.31%，本行已收紧信用卡授信政策。",
    "公司业务：绿色贷款余额3120亿元，同比增长28.5%；普惠小微贷款余额4560亿元，同比增长18.2%。",
    "金融科技：全年科技投入86.4亿元，占营业收入的6.7%；智能风控平台已覆盖全部零售信贷产品。",
    "风险提示：房地产行业风险仍需关注，对公房地产贷款不良率为3.65%，较年初上升0.42个百分点。",
    "利润分配：董事会建议每10股派发现金股利3.2元（含税），现金分红比例为30.1%。",
]

def tokenize(text):
    s = re.sub(r"[^\w]", "", text.lower())          # 去掉标点空格（\w 包含中文、字母、数字）
    return [s[i:i + 2] for i in range(len(s) - 1)]   # 字二元组

print("分词示例：", tokenize("不良贷款率是多少？"))

# —— 手写 TF-IDF ——
docs_tokens = [tokenize(d) for d in KB]
vocab = {t: i for i, t in enumerate(sorted({t for ts in docs_tokens for t in ts}))}
N = len(KB)
df = np.zeros(len(vocab))
for ts in docs_tokens:
    for t in set(ts):
        df[vocab[t]] += 1
idf = np.log((1 + N) / (1 + df)) + 1

def vectorize(tokens):
    v = np.zeros(len(vocab))
    for t in tokens:
        if t in vocab:                               # 词表外的词直接忽略
            v[vocab[t]] += 1
    v *= idf
    norm = np.linalg.norm(v)
    return v / norm if norm > 0 else v

M = np.vstack([vectorize(ts) for ts in docs_tokens])  # 每行一个块的向量
print(f"知识库 {N} 个块，词表大小 {len(vocab)}")

for q in ["不良贷款率是多少？", "科技投入占营收的比例", "房地产贷款风险", "坏账多不多"]:
    scores = M @ vectorize(tokenize(q))
    top = np.argsort(-scores)[:2]
    print(f"\n问：{q}")
    for i in top:
        print(f"  [{scores[i]:.3f}] {KB[i][:30]}…")

print("\n⚠️ “坏账多不多” 的得分全是 0：它和“不良贷款”意思一样，但没有共同的字——关键词检索的天花板。")
print("   解决：向量检索（embedding），用语义相似度代替字面匹配；实务中常把两者混合（hybrid search）。")

# —— 滑动窗口分块示例 ——
long_text = "".join(KB)
size, overlap = 80, 20
chunks = [long_text[i:i + size] for i in range(0, len(long_text), size - overlap)]
print(f"\n全文 {len(long_text)} 字 → 窗口 {size}、重叠 {overlap} → {len(chunks)} 块；相邻块共享 {overlap} 个字：")
print("  块1结尾：", chunks[0][-overlap:], "\n  块2开头：", chunks[1][:overlap])
