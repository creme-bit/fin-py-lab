# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)                       # 固定随机种子 → 结果可复现
dates = pd.bdate_range("2023-01-02", periods=250)     # 250 个工作日 ≈ 1 年交易日
log_ret = rng.normal(loc=0.0003, scale=0.015, size=len(dates))
close = 100 * np.exp(np.cumsum(log_ret))              # 几何布朗运动

df = pd.DataFrame({"close": close}, index=dates)
df.index.name = "date"
df["volume"] = rng.integers(1_000_000, 5_000_000, size=len(dates))

print("索引类型:", type(df.index).__name__, "| 行数:", len(df))
show(df.head())

# —— 时间索引的三种常用操作 ——
print("2023 年 3 月共有交易日：", len(df.loc["2023-03"]))           # 1) 按字符串切片
weekly = df["close"].resample("W-FRI").last()                       # 2) 重采样为周频（取每周五收盘）
print("周频数据条数：", len(weekly))

df["ret"] = df["close"].pct_change()                                # 3) 简单收益率
df["log_ret"] = np.log(df["close"]).diff()                          #    对数收益率
show(df.head())
print("对数收益率全年相加 =", round(df["log_ret"].sum(), 4),
      " | 用首尾价格算 =", round(np.log(df["close"].iloc[-1] / df["close"].iloc[0]), 4))
