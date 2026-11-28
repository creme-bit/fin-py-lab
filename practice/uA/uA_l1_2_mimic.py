# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(2)
dates = pd.bdate_range("2022-01-03", periods=300)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0.0002, 0.015, len(dates)))), index=dates)

# TODO 1：把预测周期 H 改成 10
H = 5
# TODO 2：新增特征 "ma_gap" = close / close.rolling(10).mean() - 1
df = pd.DataFrame({
    "mom_5": close / close.shift(5) - 1,
    "vol_20": close.pct_change().rolling(20).std(),
})
df["fwd_ret"] = close.shift(-H) / close - 1
df = df.dropna()
df["y"] = (df["fwd_ret"] > 0).astype(int)

print("样本数:", len(df), "| 最后一个样本日期:", df.index[-1].date(), "| 行情最后一天:", dates[-1].date())
print("各特征与未来收益的相关系数：")
print(df.drop(columns="y").corr()["fwd_ret"].drop("fwd_ret").round(3))
