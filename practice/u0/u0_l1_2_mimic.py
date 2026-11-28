# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
dates = pd.bdate_range("2023-01-02", periods=250)

# TODO 1：生成两只股票。A：日波动 1%；B：日波动 2.5%（把 scale 改成不同的值）
ret_a = rng.normal(0.0003, 0.010, len(dates))
ret_b = rng.normal(0.0003, 0.010, len(dates))

prices = pd.DataFrame({
    "A": 100 * np.exp(np.cumsum(ret_a)),
    "B": 100 * np.exp(np.cumsum(ret_b)),
}, index=dates)

# TODO 2：把周频改成月频（提示：月末用 "ME"）
weekly = prices.resample("W-FRI").last()
weekly_ret = weekly.pct_change().dropna()

show(weekly_ret.head())
print("年化波动率（日收益 std × √252）：")
print((prices.pct_change().std() * np.sqrt(252)).round(3))
