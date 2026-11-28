# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

idx = pd.MultiIndex.from_product([pd.bdate_range("2023-01-02", periods=10), ["A", "B", "C"]], names=["date", "code"])
panel = pd.DataFrame({"x": np.arange(30)}, index=idx)

unique_dates = panel.index.get_level_values("date").unique().sort_values()
train_dates, test_dates = unique_dates[:6], unique_dates[7:]       # 中间空 1 天作为 gap
train = panel[panel.index.get_level_values("date").isin(train_dates)]
test = panel[panel.index.get_level_values("date").isin(test_dates)]
print("训练集最后日期:", train.index.get_level_values(0).max().date(), "| 测试集第一天:", test.index.get_level_values(0).min().date())
print("训练行数:", len(train), "测试行数:", len(test))
