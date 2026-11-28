# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(41)
dates = pd.bdate_range("2021-01-04", periods=756)                       # 约 3 年
r = pd.Series(rng.normal(0.0005, 0.012, len(dates)), index=dates)
r.iloc[300:340] -= 0.006                                                  # 人为制造一段回撤

nav = (1 + r).cumprod()
n = len(r)
total = nav.iloc[-1] - 1
ann_ret = nav.iloc[-1] ** (252 / n) - 1
ann_vol = r.std() * np.sqrt(252)
sharpe = r.mean() / r.std() * np.sqrt(252)

nav0 = pd.concat([pd.Series([1.0], index=[dates[0] - pd.offsets.BDay(1)]), nav])   # 补上起点 1
dd = nav0 / nav0.cummax() - 1
mdd = dd.min()
trough = dd.idxmin()
peak = nav0.loc[:trough].idxmax()
recover = nav0.loc[trough:][nav0.loc[trough:] >= nav0.loc[peak]].index
print(f"累计收益 {total:.2%} | 年化收益 {ann_ret:.2%}（算术近似 {r.mean() * 252:.2%}）")
print(f"年化波动 {ann_vol:.2%} | 夏普 {sharpe:.2f} | 胜率 {(r > 0).mean():.1%}")
print(f"最大回撤 {mdd:.2%}：从 {peak.date()} 的高点跌到 {trough.date()}，"
      + (f"{recover[0].date()} 才回到新高" if len(recover) else "至今未回到新高"))
print(f"卡玛比率 {ann_ret / abs(mdd):.2f}")

# 按年度统计——面试时常被要求“把绩效按年拆开”
yearly = pd.DataFrame({
    "收益": r.groupby(r.index.year).apply(lambda x: (1 + x).prod() - 1),
    "夏普": r.groupby(r.index.year).apply(lambda x: x.mean() / x.std() * np.sqrt(252)),
})
show(yearly)

import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 1, figsize=(8, 4), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
axes[0].plot(nav0, lw=1); axes[0].plot(nav0.cummax(), lw=0.8, ls="--", color="gray"); axes[0].set_title("NAV and running peak")
axes[0].axvspan(peak, trough, color="red", alpha=0.15)
axes[1].fill_between(dd.index, dd.values, 0, color="#e45756"); axes[1].set_title("Drawdown")
plt.tight_layout()
