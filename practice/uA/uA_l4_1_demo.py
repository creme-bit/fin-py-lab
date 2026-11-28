# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

# —— 面板数据（与 A-1 相同的生成方式，信号稍强）+ 3 列纯噪声特征 ——
rng = np.random.default_rng(1)
n_days, n_stocks, H = 500, 40, 5
dates = pd.bdate_range("2021-01-04", periods=n_days)
codes = [f"S{i:02d}" for i in range(n_stocks)]
q = rng.normal(0, 1, n_stocks) + np.cumsum(rng.normal(0, 0.05, (n_days, n_stocks)), axis=0)
ret = np.zeros((n_days, n_stocks))
for t in range(1, n_days):
    ret[t] = 0.0015 * q[t - 1] - 0.08 * ret[t - 1] + rng.normal(0, 0.02, n_stocks)
close = pd.DataFrame(100 * np.exp(np.cumsum(ret, axis=0)), index=dates, columns=codes)
feats = {
    "quality": pd.DataFrame(q + rng.normal(0, 0.5, q.shape), index=dates, columns=codes),
    "rev_1": close.pct_change(),
    "mom_5": close / close.shift(5) - 1,
    "mom_20": close / close.shift(20) - 1,
    "vol_20": close.pct_change().rolling(20).std(),
}
for i in range(3):
    feats[f"noise_{i}"] = pd.DataFrame(rng.normal(size=close.shape), index=dates, columns=codes)
data = pd.DataFrame({k: v.unstack() for k, v in feats.items()})
data["fwd"] = (close.shift(-H) / close - 1).unstack()
data = data.swaplevel().sort_index().dropna()
data["y"] = (data.groupby(level=0)["fwd"].rank(pct=True) > 0.5).astype(int)

# —— 按日期切分：训练 / 验证 / 测试，每段之间留 H 天 gap ——
d = data.index.get_level_values(0)
ud = d.unique()
c1, c2 = int(len(ud) * 0.6), int(len(ud) * 0.8)
i_tr = d < ud[c1 - H]
i_va = (d >= ud[c1]) & (d < ud[c2 - H])
i_te = d >= ud[c2]
X, y = data.drop(columns=["fwd", "y"]), data["y"]
print("训练/验证/测试 样本数:", i_tr.sum(), i_va.sum(), i_te.sum())

# —— 原生 API 训练 + early stopping（各版本 LightGBM 都稳定）——
params = dict(objective="binary", metric="auc", learning_rate=0.03, num_leaves=15, min_child_samples=100,
              subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbosity=-1, seed=0)
dtr = lgb.Dataset(X[i_tr], y[i_tr])
dva = lgb.Dataset(X[i_va], y[i_va], reference=dtr)
booster = lgb.train(params, dtr, num_boost_round=500, valid_sets=[dva],
                    callbacks=[lgb.early_stopping(50, verbose=False)])
print("early stopping 选出的树数量:", booster.best_iteration)
for name, idx in [("训练", i_tr), ("验证", i_va), ("测试", i_te)]:
    print(f"{name} AUC = {roc_auc_score(y[idx], booster.predict(X[idx], num_iteration=booster.best_iteration)):.4f}")

imp = pd.DataFrame({
    "gain": booster.feature_importance("gain"),
    "split": booster.feature_importance("split"),
}, index=X.columns).sort_values("gain", ascending=False)
imp["gain_pct"] = imp["gain"] / imp["gain"].sum()
show(imp)

import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(6, 3))
colors = ["#e45756" if c.startswith("noise") else "#4c78a8" for c in imp.index]
ax.barh(imp.index[::-1], imp["gain_pct"][::-1], color=colors[::-1])
ax.set_title("Feature importance (gain share)   red = pure noise")
plt.tight_layout()
