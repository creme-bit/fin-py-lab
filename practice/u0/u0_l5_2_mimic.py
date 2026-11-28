# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
dates = pd.bdate_range("2022-01-03", periods=300)
close = pd.Series(50 * np.exp(np.cumsum(rng.normal(0, 0.012, len(dates)))), index=dates)
close.iloc[[50, 51, 120]] = np.nan     # 几个停牌日

def build_features(c):
    c = c.interpolate()                                   # ? 泄露 1：缺失填充方式
    f = pd.DataFrame(index=c.index)
    f["ma_gap"] = c / c.rolling(10, center=True).mean() - 1   # ? 泄露 2：窗口位置
    f["mom_5"] = c / c.shift(5) - 1
    f["vol_z"] = (c.pct_change() - c.pct_change().mean()) / c.pct_change().std()  # ? 泄露 3：标准化方式
    return f
    # 提示：1 → ffill()；2 → 去掉 center=True；3 → 改用滚动 60 日均值与标准差：
    #       r = c.pct_change(); (r - r.rolling(60).mean()) / r.rolling(60).std()

cuts = dates[[50, 100, 180, 250]]   # 50 是停牌日
full = build_features(close)
for col in full.columns:
    ok = all(np.isclose(full.loc[t, col], build_features(close.loc[:t]).iloc[-1][col], equal_nan=True) for t in cuts)
    print(f"{col:<7}", "✅ 无前视" if ok else "❌ 有前视")
