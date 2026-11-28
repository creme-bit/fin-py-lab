# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
r = pd.Series(rng.normal(0.0004, 0.01, 504), index=pd.bdate_range("2022-01-03", periods=504))

rf_annual = 0.02                       # 年化无风险利率 2%
rf_daily = rf_annual / 252

# TODO 1：夏普改为用超额收益计算：excess = r - rf_daily，sharpe = excess.mean() / excess.std() * √252
sharpe = r.mean() / r.std() * np.sqrt(252)

# TODO 2：索提诺比率：分母只用“下行波动” downside = r[r < 0].std() * √252，
#         sortino = (r.mean() * 252) / downside
sortino = None

print(f"夏普 = {sharpe:.3f}，索提诺 = {sortino}")
