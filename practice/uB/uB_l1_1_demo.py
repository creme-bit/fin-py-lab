# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

# 模拟带“趋势段”的价格：漂移项按阶段切换，均线策略才有用武之地
rng = np.random.default_rng(21)
n = 750
drift = np.repeat(rng.choice([-0.0015, 0.0005, 0.0015], size=n // 75), 75)
vol = np.repeat(rng.choice([0.008, 0.015, 0.03], size=n // 75), 75)
dates = pd.bdate_range("2021-01-04", periods=n)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(drift, vol))), index=dates)
ret = close.pct_change().fillna(0)

fast, slow = 10, 40
ma_f, ma_s = close.rolling(fast).mean(), close.rolling(slow).mean()
signal = (ma_f > ma_s).astype(float)                 # t 日收盘后算出：1=看多，0=空仓

position = signal.shift(1).fillna(0)                 # ✅ t+1 日才持仓
strat = position * ret
leak = signal * ret                                  # ❌ 当天信号吃当天收益

def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252)

print(f"买入持有 夏普 = {sharpe(ret):.2f}")
print(f"均线策略 夏普 = {sharpe(strat):.2f}（正确）   vs   {sharpe(leak):.2f}（漏了 shift，虚高）")
print(f"平均持仓 = {position.mean():.2f} | 换仓次数 = {int(position.diff().abs().sum())}")

# —— 多空版本：信号 ∈ {-1, +1} ——
ls_pos = np.sign(ma_f - ma_s).shift(1).fillna(0)
print(f"多空版本 夏普 = {sharpe(ls_pos * ret):.2f}")

# —— 波动率目标：目标年化 15%，杠杆上限 2 倍 ——
realized = ret.rolling(20).std() * np.sqrt(252)
vt_weight = (0.15 / realized).clip(upper=2.0).shift(1).fillna(0)
vt_strat = position * vt_weight * ret
print(f"均线 + 波动率目标 夏普 = {sharpe(vt_strat):.2f}")
print(f"滚动年化波动的波动（越小越稳）：原策略 {(strat.rolling(60).std() * np.sqrt(252)).std():.3f}"
      f" → 波动率目标后 {(vt_strat.rolling(60).std() * np.sqrt(252)).std():.3f}")

import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 1, figsize=(8, 4.5), sharex=True)
axes[0].plot(close, lw=1, label="close"); axes[0].plot(ma_f, lw=0.8, label=f"MA{fast}"); axes[0].plot(ma_s, lw=0.8, label=f"MA{slow}")
axes[0].legend(fontsize=8)
axes[1].plot((1 + ret).cumprod(), label="buy & hold"); axes[1].plot((1 + strat).cumprod(), label="MA cross")
axes[1].plot((1 + vt_strat).cumprod(), label="MA cross + vol target"); axes[1].legend(fontsize=8)
plt.tight_layout()
