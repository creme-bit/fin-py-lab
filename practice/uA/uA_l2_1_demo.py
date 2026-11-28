# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold, TimeSeriesSplit, cross_val_score
from sklearn.ensemble import HistGradientBoostingClassifier

rng = np.random.default_rng(7)
n, H = 1500, 20
dates = pd.bdate_range("2018-01-01", periods=n)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, n))), index=dates)   # 纯随机游走：不可预测！

# 两个缓慢变化、但与未来收益**毫无关系**的特征
x1, x2 = np.zeros(n), np.zeros(n)
for t in range(1, n):
    x1[t] = 0.99 * x1[t - 1] + rng.normal()
    x2[t] = 0.98 * x2[t - 1] + rng.normal()
feat = pd.DataFrame({"x1": x1, "x2": x2, "mom_20": close / close.shift(20) - 1}, index=dates)
fwd = close.shift(-H) / close - 1                                    # 未来 20 日收益（标签窗口重叠）
mask = fwd.notna() & feat.notna().all(axis=1)
X, y = feat[mask], (fwd[mask] > 0).astype(int)

model = HistGradientBoostingClassifier(max_iter=100, random_state=0)
auc_shuffle = cross_val_score(model, X, y, cv=KFold(5, shuffle=True, random_state=0), scoring="roc_auc")
auc_ts = cross_val_score(model, X, y, cv=TimeSeriesSplit(5, gap=H), scoring="roc_auc")
print(f"❌ 随机打乱 KFold  平均 AUC = {auc_shuffle.mean():.3f}   ← 在随机游走上“预测”成功？假象！")
print(f"✅ 时序切分+gap    平均 AUC = {auc_ts.mean():.3f}   ← 0.5 左右，才是真相")

# 画出时序切分的结构
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 2.6))
for k, (tr, te) in enumerate(TimeSeriesSplit(5, gap=H).split(X)):
    ax.barh(k, tr[-1] - tr[0] + 1, left=tr[0], color="#4c78a8")
    ax.barh(k, te[-1] - te[0] + 1, left=te[0], color="#f58518")
ax.set_yticks(range(5), [f"fold {k + 1}" for k in range(5)])
ax.set_xlabel("sample position (time ->)    blue = train   orange = test   blank = gap")
ax.invert_yaxis()
plt.tight_layout()
