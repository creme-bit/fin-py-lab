# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(11)
dates = pd.bdate_range("2023-01-02", periods=120)
codes = ["A", "B", "C", "D", "E"]
close = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.015, (len(dates), len(codes))), axis=0)),
                     index=dates, columns=codes)

# TODO 1：把窗口改成 40 天、跳过最近 3 天：close.shift(3) / close.shift(43) - 1
mom = close / close.shift(20) - 1

# TODO 2：构造 5 日短期反转因子 rev_5 = -(close / close.shift(5) - 1)（涨得多 → 分低）
rev_5 = None

# TODO 3：把 rev_5 也加进下面的对比表
table = pd.DataFrame({"mom": mom.iloc[-1]})
show(table.round(4))
print("两个因子在最后一天的横截面相关性（实现 rev_5 后再算）：",
      None if rev_5 is None else round(mom.iloc[-1].corr(rev_5.iloc[-1]), 3))
