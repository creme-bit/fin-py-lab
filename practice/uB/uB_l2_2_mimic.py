# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(32)
close = pd.Series(10 * np.exp(np.cumsum(rng.normal(0.0003, 0.015, 400))), index=pd.bdate_range("2022-01-03", periods=400))
ret = close.pct_change().fillna(0)
position = (close.rolling(5).mean() > close.rolling(20).mean()).astype(float).shift(1).fillna(0)

commission = 0.0003      # 佣金：买卖双边都收
stamp_tax = 0.0005       # 印花税：只在卖出时收

change = position.diff().fillna(position.iloc[0])
buy = change.clip(lower=0)            # 仓位增加 = 买入
sell = (-change).clip(lower=0)        # 仓位减少 = 卖出

# TODO：把成本改成 commission × (buy + sell) + stamp_tax × sell
cost = commission * (buy + sell)

strat = position * ret - cost
print(f"总成本占用 {cost.sum():.2%}，策略总收益 {(1 + strat).prod() - 1:.2%}")
