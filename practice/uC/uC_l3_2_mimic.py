# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

KB = [
    "资产质量：不良贷款率为1.08%，较年初下降0.04个百分点；拨备覆盖率为268.4%。",
    "零售业务：信用卡不良率上升至2.31%，本行已收紧信用卡授信政策。",
    "风险提示：对公房地产贷款不良率为3.65%，较年初上升0.42个百分点。",
    "利润分配：每10股派发现金股利3.2元（含税），现金分红比例为30.1%。",
]

# TODO 1：把 n 改成 3（字三元组），观察检索得分和排序的变化
n = 2
def tokenize(text):
    s = re.sub(r"[^\w]", "", text.lower())
    return [s[i:i + n] for i in range(len(s) - n + 1)]

vec = TfidfVectorizer(analyzer=tokenize)          # sklearn 允许传入自定义分词函数
X = vec.fit_transform(KB)

# TODO 2：换几个问题试试，比如 "信用卡风险怎么样"、"分红多少"
query = "房地产不良率"
scores = (X @ vec.transform([query]).T).toarray().ravel()
for i in np.argsort(-scores):
    print(f"[{scores[i]:.3f}] {KB[i][:24]}…")
