# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve

rng = np.random.default_rng(0)
n = 5000
y = (rng.uniform(size=n) < 0.02).astype(int)                 # 2% 违约率
score = rng.normal(0, 1, n) + 1.2 * y                          # 违约者分数整体偏高

# 准确率陷阱
print("全部预测为 0 的准确率：", round((y == 0).mean(), 4), "← 看起来很高，其实没用")

# 手写 AUC（秩公式）
ranks = pd.Series(score).rank()                                # 平均名次处理并列
P, N = y.sum(), len(y) - y.sum()
auc_manual = (ranks[y == 1].sum() - P * (P + 1) / 2) / (P * N)
print(f"手写 AUC = {auc_manual:.4f}   sklearn = {roc_auc_score(y, score):.4f}")

# 手写 KS：按分数从高到低累计
order = np.argsort(-score)
tpr = np.cumsum(y[order]) / P
fpr = np.cumsum(1 - y[order]) / N
ks_manual = np.max(tpr - fpr)
fpr_s, tpr_s, _ = roc_curve(y, score)
print(f"手写 KS  = {ks_manual:.4f}   sklearn roc_curve 推出 = {np.max(tpr_s - fpr_s):.4f}")

# —— 因子 IC：20 只股票 × 120 天 ——
dates = pd.bdate_range("2023-01-02", periods=120)
codes = [f"S{i:02d}" for i in range(20)]
factor = pd.DataFrame(rng.normal(0, 1, (120, 20)), index=dates, columns=codes)
fwd_ret = 0.0015 * factor + rng.normal(0, 0.03, (120, 20))     # 下期收益 = 微弱因子效应 + 大量噪声

ic = factor.corrwith(fwd_ret, axis=1)                          # 每天一个 Pearson IC
rank_ic = factor.rank(axis=1).corrwith(fwd_ret.rank(axis=1), axis=1)   # RankIC
print(f"\nIC 均值 = {ic.mean():.4f} | RankIC 均值 = {rank_ic.mean():.4f} | ICIR = {rank_ic.mean() / rank_ic.std():.3f}")
print(f"IC > 0 的天数占比 = {(rank_ic > 0).mean():.1%}")

import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 2.8))
ax.bar(rank_ic.index, rank_ic.values, width=1.5, color=np.where(rank_ic > 0, "#4c78a8", "#e45756"))
ax.plot(rank_ic.index, rank_ic.cumsum() / 10, color="black", label="cumulative RankIC / 10")
ax.axhline(0, color="gray", lw=0.8); ax.legend(); ax.set_title("Daily RankIC")
plt.tight_layout()
