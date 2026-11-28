# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(53)
n = 1260
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.012, n))), index=pd.bdate_range("2019-01-02", periods=n))

def strat_ret(c, fast, slow):
    pos = np.sign(c.rolling(fast).mean() - c.rolling(slow).mean()).shift(1).fillna(0)
    return pos * c.pct_change().fillna(0)

# TODO 1：把切分长度从 252（1 年）改成 126（半年），看每段的最佳参数是否更“乱跳”
seg_len = 252
# TODO 2：在 params 里多加几组参数，例如 (3, 15)、(15, 90)
params = [(5, 20), (10, 40), (20, 60), (30, 120)]

for start in range(0, n - seg_len + 1, seg_len):
    seg = slice(start, start + seg_len)
    s = {p: strat_ret(close, *p).iloc[seg] for p in params}
    sh = {p: r.mean() / r.std() * np.sqrt(252) for p, r in s.items()}
    best = max(sh, key=sh.get)
    print(f"{close.index[start].date()} 起：最佳参数 {best}，夏普 {sh[best]:.2f}")
