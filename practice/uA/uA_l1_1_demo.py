# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

# 风控小例子：① 负债率高 **且** 收入低才危险（交叉效应）② 年龄太小或太大都更危险（非单调）
rng = np.random.default_rng(0)
n = 4000
debt = rng.uniform(0, 1, n)
income = rng.lognormal(10, 0.5, n)
age = rng.integers(18, 70, n)
logit = -3 + 3 * ((debt > 0.6) & (income < 20000)) + 2 * ((age < 25) | (age > 60))
y = rng.uniform(size=n) < 1 / (1 + np.exp(-logit))
X = pd.DataFrame({"debt": debt, "income": income, "age": age})

tr, te = slice(0, 3000), slice(3000, None)          # 这里样本彼此独立，按顺序切即可
lr = LogisticRegression(max_iter=1000).fit(X[tr], y[tr])
gbm = HistGradientBoostingClassifier(max_iter=100, max_depth=3, random_state=0).fit(X[tr], y[tr])
print("违约率:", round(y.mean(), 3))
print("逻辑回归 AUC:", round(roc_auc_score(y[te], lr.predict_proba(X[te])[:, 1]), 3), " ← 学不到 U 型和交叉")
print("树模型   AUC:", round(roc_auc_score(y[te], gbm.predict_proba(X[te])[:, 1]), 3), " ← 自动学到了")
