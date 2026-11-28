# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import pandas as pd

prices = pd.Series([10.0, 10.2, 10.5, 10.1, 10.8, 11.0, 10.7, 11.3, 11.6, 11.2])
rets = prices.pct_change()                        # = 你写的 daily_returns
print("区间收益", f"{prices.iloc[-1] / prices.iloc[0] - 1:+.2%}")
print("上涨天数", int((rets > 0).sum()))
print("最大回撤", f"{(prices / prices.cummax() - 1).min():.2%}")   # = 你写的 max_drawdown
