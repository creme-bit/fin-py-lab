# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
from sklearn.model_selection import TimeSeriesSplit

n = 100
# TODO 1：把 gap 改成 5，观察训练集末尾怎么变化
# TODO 2：加上 max_train_size=30，变成滚动窗口，观察训练集起点怎么变化
tscv = TimeSeriesSplit(n_splits=4, test_size=10, gap=0)

for k, (tr, te) in enumerate(tscv.split(np.arange(n))):
    print(f"fold {k + 1}: 训练 [{tr[0]:>2} ~ {tr[-1]:>2}] 共 {len(tr):>2} 个 | 测试 [{te[0]} ~ {te[-1]}]")
