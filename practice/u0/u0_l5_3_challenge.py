# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def truncation_test(factor_func, close, cut_dates):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_rng = np.random.default_rng(9)
_d = pd.bdate_range("2022-01-03", periods=200)
_c = pd.Series(30 * np.exp(np.cumsum(_rng.normal(0, 0.01, 200))), index=_d)
_cuts = _d[[30, 90, 150]]
assert truncation_test(lambda c: c / c.shift(10) - 1, _c, _cuts) is True, "动量因子无前视，应返回 True"
assert truncation_test(lambda c: c.pct_change().rolling(20).std(), _c, _cuts) is True, "滚动波动率无前视，应返回 True"
assert truncation_test(lambda c: c.rolling(11, center=True).mean(), _c, _cuts) is False, "居中窗口有前视，应返回 False"
assert truncation_test(lambda c: c / c.max(), _c, _cuts) is False, "除以全样本最大值有前视，应返回 False"
assert truncation_test(lambda c: c.shift(-1) / c - 1, _c, _cuts) is False, "shift(-1) 有前视，应返回 False"
assert truncation_test(lambda c: c / c.shift(500) - 1, _c, _cuts) is True, "全是 NaN 也算一致，应返回 True"
print("✅ 全部检查通过")
