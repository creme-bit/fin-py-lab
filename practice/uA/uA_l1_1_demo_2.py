# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

# —— 模拟 30 只股票 × 400 天，埋入一个弱信号：quality 高的股票未来收益略高 ——
rng = np.random.default_rng(1)
n_days, n_stocks = 400, 30
dates = pd.bdate_range("2022-01-03", periods=n_days)
codes = [f"S{i:02d}" for i in range(n_stocks)]
q = rng.normal(0, 1, n_stocks) + np.cumsum(rng.normal(0, 0.05, (n_days, n_stocks)), axis=0)
ret = np.zeros((n_days, n_stocks))
for t in range(1, n_days):
    ret[t] = 0.0008 * q[t - 1] - 0.08 * ret[t - 1] + rng.normal(0, 0.02, n_stocks)
close = pd.DataFrame(100 * np.exp(np.cumsum(ret, axis=0)), index=dates, columns=codes)
quality = pd.DataFrame(q + rng.normal(0, 0.5, q.shape), index=dates, columns=codes)  # 观测到的质量分带噪声

H = 5
feats = {
    "quality": quality,
    "mom_5": close / close.shift(5) - 1,
    "mom_20": close / close.shift(20) - 1,
    "vol_20": close.pct_change().rolling(20).std(),
}
fwd_ret = close.shift(-H) / close - 1                       # 标签用未来（只能用于 y）

# 宽表 → 长表：每行一个 (date, code)
data = pd.DataFrame({k: v.unstack() for k, v in feats.items()})
data["fwd_ret"] = fwd_ret.unstack()
data = data.swaplevel().sort_index()
data.index.names = ["date", "code"]
data = data.dropna()                                         # 先丢掉特征预热期 & 标签尾部的 NaN
data["y"] = (data.groupby(level="date")["fwd_ret"].rank(pct=True) > 0.5).astype(int)  # 横截面相对标签

print("数据集形状:", data.shape, "| 日期范围:", data.index.get_level_values(0).min().date(), "~",
      data.index.get_level_values(0).max().date())
print("最后一个可用日期应比行情最后一天早", H, "个交易日：", dates[-1].date(), "→", dates[-1 - H].date())
print("标签均值（应接近 0.5）:", round(data["y"].mean(), 3))
show(data.head(6))
