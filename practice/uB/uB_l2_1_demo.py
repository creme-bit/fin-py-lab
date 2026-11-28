# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(31)
n = 500
dates = pd.bdate_range("2022-01-03", periods=n)
drift = np.repeat(rng.choice([-0.001, 0.0012], size=n // 50), 50)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(drift, 0.013))), index=dates)
ret = close.pct_change().fillna(0)

def ma_pos(c, fast, slow):
    return (c.rolling(fast).mean() > c.rolling(slow).mean()).astype(float).shift(1).fillna(0)

def run(position, cost):
    turnover = position.diff().abs()
    turnover.iloc[0] = abs(position.iloc[0])
    strat = position * ret - cost * turnover
    return strat, turnover

rows = {}
for name, (f, s) in {"慢速 (20,60)": (20, 60), "快速 (2,5)": (2, 5)}.items():
    pos = ma_pos(close, f, s)
    for cost in [0, 0.001, 0.003]:
        strat, to = run(pos, cost)
        nav = (1 + strat).cumprod()
        rows[(name, cost)] = {"年化换手(倍)": to.sum() / n * 252, "总收益": nav.iloc[-1] - 1,
                              "夏普": strat.mean() / strat.std() * np.sqrt(252)}
show(pd.DataFrame(rows).T.rename_axis(["策略", "单边成本"]))
print("结论：高换手策略对成本极其敏感，回测不加成本 = 自欺欺人")

# 复利 vs 简单累加
strat, _ = run(ma_pos(close, 20, 60), 0.001)
print(f"\n复利净值终值 {(1 + strat).cumprod().iloc[-1]:.4f}  vs  简单累加 {1 + strat.cumsum().iloc[-1]:.4f}")

# —— 多资产等权组合（每天再平衡到等权）——
R = pd.DataFrame(rng.normal(0.0004, [0.01, 0.015, 0.02], size=(n, 3)), index=dates, columns=["A", "B", "C"])
w = pd.Series([1 / 3] * 3, index=R.columns)
port = (R * w).sum(axis=1)
print(f"\n等权组合年化波动 {port.std() * np.sqrt(252):.2%}，单资产平均 {(R.std() * np.sqrt(252)).mean():.2%} ← 分散化降低波动")

import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 3))
for cost in [0, 0.001, 0.003]:
    s, _ = run(ma_pos(close, 2, 5), cost)
    ax.plot((1 + s).cumprod(), label=f"fast MA(2,5) cost={cost}")
ax.plot((1 + ret).cumprod(), color="gray", lw=0.8, label="buy & hold")
ax.legend(fontsize=8); ax.set_title("Same signal, different transaction costs")
plt.tight_layout()
