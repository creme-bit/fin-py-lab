# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(22)
n = 600
drift = np.repeat(rng.choice([-0.001, 0.001], size=n // 100), 100)
close = pd.Series(50 * np.exp(np.cumsum(rng.normal(drift, 0.012))), index=pd.bdate_range("2022-01-03", periods=n))
ret = close.pct_change().fillna(0)

# TODO 1：把均线参数改成 (20, 60)
fast, slow = 5, 20
signal = (close.rolling(fast).mean() > close.rolling(slow).mean()).astype(float)

# TODO 2：改成多空信号：看多 +1，看空 -1（提示：signal * 2 - 1，或 np.sign(ma_f - ma_s)）
position = signal.shift(1).fillna(0)

strat = position * ret
print(f"fast={fast}, slow={slow}: 年化收益 {strat.mean() * 252:.2%}，夏普 {strat.mean() / strat.std() * np.sqrt(252):.2f}")
print("仓位取值:", sorted(position.unique().tolist()))
