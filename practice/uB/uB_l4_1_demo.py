# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(52)
n = 1008                                                   # 4 年
dates = pd.bdate_range("2020-01-02", periods=n)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.012, n))), index=dates)   # 零漂移随机游走：任何策略期望都赚不到钱

def strat_ret(c, fast, slow, cost=0.0005):
    pos = np.sign(c.rolling(fast).mean() - c.rolling(slow).mean()).shift(1).fillna(0)   # 多空均线
    return pos * c.pct_change().fillna(0) - cost * pos.diff().abs().fillna(0)

def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252)

IS, OOS = slice(0, 504), slice(504, None)                   # 前 2 年样本内，后 2 年样本外
fasts, slows = [2, 3, 5, 8, 10, 15, 20, 30], [10, 20, 30, 40, 60, 80, 100, 120]
rows = []
for f in fasts:
    for s in slows:
        if f < s:
            r = strat_ret(close, f, s)
            rows.append({"fast": f, "slow": s, "IS": sharpe(r.iloc[IS]), "OOS": sharpe(r.iloc[OOS])})
grid = pd.DataFrame(rows)
best = grid.loc[grid["IS"].idxmax()]
print(f"共测试 {len(grid)} 组参数")
print(f"样本内最佳: fast={best.fast:.0f}, slow={best.slow:.0f}，IS 夏普 {best.IS:.2f}  →  OOS 夏普 {best.OOS:.2f}")
print(f"所有参数 IS 夏普的中位数 {grid['IS'].median():.2f}；IS 与 OOS 夏普的相关系数 {grid['IS'].corr(grid['OOS']):.2f}")

# —— 更极端：200 个“抛硬币”策略 ——
R = close.pct_change().fillna(0).to_numpy()
coin = []
for k in range(200):
    pos = np.repeat(rng.choice([-1, 1], size=n // 5 + 1), 5)[:n]     # 每周随机决定多空
    sr = pd.Series(pos * R)
    coin.append((sharpe(sr[:504]), sharpe(sr[504:])))
coin = np.array(coin)
i = coin[:, 0].argmax()
print(f"\n200 个随机策略中样本内最好的：IS 夏普 {coin[i, 0]:.2f} → OOS 夏普 {coin[i, 1]:.2f}")
print(f"200 个随机策略 OOS 夏普的平均值 {coin[:, 1].mean():.2f}（本来就应该是 0 附近）")

import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
heat = grid.pivot(index="fast", columns="slow", values="IS")
im = axes[0].imshow(heat.values, cmap="RdYlGn", vmin=-1.5, vmax=1.5, aspect="auto")
axes[0].set_xticks(range(len(heat.columns)), heat.columns); axes[0].set_yticks(range(len(heat.index)), heat.index)
axes[0].set_xlabel("slow"); axes[0].set_ylabel("fast"); axes[0].set_title("In-sample Sharpe (random walk!)")
fig.colorbar(im, ax=axes[0])
axes[1].scatter(grid["IS"], grid["OOS"], s=14); axes[1].axhline(0, color="gray", lw=0.8); axes[1].axvline(0, color="gray", lw=0.8)
axes[1].set_xlabel("IS Sharpe"); axes[1].set_ylabel("OOS Sharpe"); axes[1].set_title("IS vs OOS")
plt.tight_layout()
