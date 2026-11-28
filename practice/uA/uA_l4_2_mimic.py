# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

rng = np.random.default_rng(3)
n = 5000
X = pd.DataFrame(rng.normal(size=(n, 6)), columns=[f"f{i}" for i in range(6)])
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.4 * X.f0 + 0.3 * X.f1 * X.f2)))).astype(int)
X_tr, y_tr, X_va, y_va = X[:3500], y[:3500], X[3500:], y[3500:]

# TODO 1：把 min_child_samples 从 5 改成 200，观察 gap 的变化
# TODO 2：再加上 subsample=0.7, subsample_freq=1, colsample_bytree=0.7 试试
params = dict(n_estimators=300, learning_rate=0.05, num_leaves=31, min_child_samples=5, verbosity=-1, random_state=0)

m = lgb.LGBMClassifier(**params).fit(X_tr, y_tr)
tr = roc_auc_score(y_tr, m.predict_proba(X_tr)[:, 1])
va = roc_auc_score(y_va, m.predict_proba(X_va)[:, 1])
print(f"train AUC={tr:.3f}  valid AUC={va:.3f}  gap={tr - va:.3f}")
