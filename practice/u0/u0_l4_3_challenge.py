# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def momentum(close, window=20, skip=0):
    pass

def volatility(close, window=20):
    pass

def cs_zscore(factor):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_rng = np.random.default_rng(5)
_c = pd.DataFrame(50 * np.exp(np.cumsum(_rng.normal(0, 0.02, (80, 4)), axis=0)),
                  index=pd.bdate_range("2023-01-02", periods=80), columns=list("WXYZ"))
_m = momentum(_c, 10, 2)
assert isinstance(_m, pd.DataFrame) and _m.shape == _c.shape, "momentum 应返回同形状 DataFrame"
assert np.isclose(_m.iloc[50, 1], _c.iloc[48, 1] / _c.iloc[38, 1] - 1), "momentum 公式不对：close.shift(skip)/close.shift(skip+window)-1"
assert _m.iloc[:12].isna().all().all() and _m.iloc[12].notna().all(), "前 skip+window 行应为 NaN"
_v = volatility(_c, 15)
assert np.isclose(_v.iloc[40, 0], _c.iloc[26:41, 0].pct_change().iloc[1:].std() * np.sqrt(252)) or \
       np.isclose(_v.iloc[40, 0], _c.pct_change().iloc[26:41, 0].std() * np.sqrt(252)), "volatility 公式不对"
assert _v.iloc[:15].isna().all().all(), "窗口不满时应为 NaN（rolling 默认行为）"
_z = cs_zscore(_m)
_row = _z.iloc[60]
assert np.isclose(_row.mean(), 0, atol=1e-9) and np.isclose(_row.std(), 1), "每行 z-score 的均值应为 0、标准差应为 1"
assert _z.iloc[0].isna().all(), "全 NaN 的行应保持 NaN"
print("✅ 全部检查通过")
