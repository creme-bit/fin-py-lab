# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(2024)
dates = pd.bdate_range("2022-01-03", periods=500)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(dates)))), index=dates)
ret = close.pct_change()

def sharpe(r):
    r = r.dropna()
    return r.mean() / r.std() * np.sqrt(252)

# 一个“神奇”策略：今天涨了就做多（信号用今天收盘价算出来）
signal = np.sign(ret)

leak = signal * ret                 # ❌ 今天的信号吃今天的收益 = 提前知道了今天涨跌
fixed = signal.shift(1) * ret       # ✅ 今天的信号，明天才能执行

print(f"❌ 泄露版夏普：{sharpe(leak):.2f}   （好得离谱 → 一定有问题）")
print(f"✅ 修正版夏普：{sharpe(fixed):.2f}   （随机游走上本来就不该赚钱）")

# —— 截断测试：只用到 cut 为止的数据 vs 用全部数据 ——
good_factor = lambda c: c / c.shift(20) - 1                               # 动量：无前视
bad_center  = lambda c: c.rolling(21, center=True).mean() / c - 1        # 居中窗口：有前视
bad_global  = lambda c: (c - c.mean()) / c.std()                         # 全样本标准化：有前视

cut = dates[300]
for name, f in [("动量", good_factor), ("居中均线", bad_center), ("全样本标准化", bad_global)]:
    full_val = f(close).loc[cut]
    trunc_val = f(close.loc[:cut]).iloc[-1]
    same = np.isclose(full_val, trunc_val, equal_nan=True)
    print(f"{name:<8} 全量算={full_val: .4f}  截断算={trunc_val: .4f}  →  {'✅ 无前视' if same else '❌ 有前视'}")
