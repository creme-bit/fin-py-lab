# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

# 简化数据：2 个有效特征 + 6 个噪声特征，信号很弱（模拟金融场景）
rng = np.random.default_rng(0)
n = 6000
X = pd.DataFrame(rng.normal(size=(n, 8)), columns=[f"f{i}" for i in range(8)])
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.3 * X.f0 - 0.2 * X.f1)))).astype(int)
X_tr, y_tr, X_va, y_va = X[:4000], y[:4000], X[4000:], y[4000:]

rows = []
for num_leaves in [3, 7, 31, 127]:
    m = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=num_leaves,
                           min_child_samples=5, verbosity=-1, random_state=0).fit(X_tr, y_tr)
    auc_tr = roc_auc_score(y_tr, m.predict_proba(X_tr)[:, 1])
    auc_va = roc_auc_score(y_va, m.predict_proba(X_va)[:, 1])
    rows.append({"num_leaves": num_leaves, "train_auc": auc_tr, "valid_auc": auc_va, "gap": auc_tr - auc_va})
show(pd.DataFrame(rows).set_index("num_leaves"))
print("规律：模型越复杂 → 训练 AUC 越接近 1，验证 AUC 反而下降 → 过拟合")
