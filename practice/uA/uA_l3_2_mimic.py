# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

rng = np.random.default_rng(1)
n = 3000
y = (rng.uniform(size=n) < 0.05).astype(int)

# TODO 1：把 strength 依次改成 0、0.5、1、2，记录 AUC 和 KS 的变化
strength = 1.0
score = rng.normal(0, 1, n) + strength * y

order = np.argsort(-score)
P, N = y.sum(), (1 - y).sum()
ks = np.max(np.cumsum(y[order]) / P - np.cumsum(1 - y[order]) / N)
print(f"strength={strength}: AUC={roc_auc_score(y, score):.3f}  KS={ks:.3f}")

# TODO 2：把 score 取负号（score = -score），AUC 会变成多少？说明什么？
