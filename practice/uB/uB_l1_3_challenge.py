# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def ma_cross_position(close, fast, slow):
    pass

def vol_target_weight(ret, target=0.10, window=20, cap=2.0):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_rng = np.random.default_rng(4)
_c = pd.Series(20 * np.exp(np.cumsum(_rng.normal(0, 0.015, 300))), index=pd.bdate_range("2022-01-03", periods=300))
_p = ma_cross_position(_c, 5, 30)
assert isinstance(_p, pd.Series) and len(_p) == 300, "应返回与 close 等长的 Series"
assert _p.dtype.kind == "f" and set(_p.unique()) <= {0.0, 1.0}, "仓位应为 0.0 / 1.0 的 float"
_raw = (_c.rolling(5).mean() > _c.rolling(30).mean()).astype(float)
assert _p.iloc[0] == 0, "第一天没有前一天信号，仓位应为 0"
assert np.array_equal(_p.iloc[1:].values, _raw.iloc[:-1].values), "仓位应等于前一天的信号（shift(1)）"
_r = _c.pct_change()
_w = vol_target_weight(_r, target=0.1, window=20, cap=2.0)
_rv = _r.rolling(20).std() * np.sqrt(252)
assert np.isclose(_w.iloc[100], min(0.1 / _rv.iloc[99], 2.0)), "权重应为 target / 前一天的年化波动（再截断到 cap）"
assert _w.max() <= 2.0 + 1e-12 and _w.notna().all(), "权重不应超过 cap，且不应有 NaN"
_calm = pd.Series(np.r_[np.zeros(1), np.full(99, 0.0001)], index=_c.index[:100])
_wc = vol_target_weight(_calm + _rng.normal(0, 1e-6, 100), target=0.1, window=20, cap=2.0)
assert np.isclose(_wc.iloc[-1], 2.0), "极低波动时应被 cap 限制在 2.0"
print("✅ 全部检查通过")
