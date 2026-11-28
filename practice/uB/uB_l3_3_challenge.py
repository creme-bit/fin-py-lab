# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def perf_report(r, periods=252):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_r = pd.Series([0.1, -0.2, 0.05, 0.1, -0.05, 0.02])
_rep = perf_report(_r)
assert isinstance(_rep, dict), "应返回 dict"
for _k in ["total_return", "ann_return", "ann_vol", "sharpe", "max_drawdown", "calmar", "win_rate"]:
    assert _k in _rep, f"缺少键 {_k}"
_nav = (1 + _r).cumprod()
assert np.isclose(_rep["total_return"], _nav.iloc[-1] - 1), "total_return 不对"
assert np.isclose(_rep["ann_return"], _nav.iloc[-1] ** (252 / 6) - 1), "ann_return 应为几何年化"
assert np.isclose(_rep["sharpe"], _r.mean() / _r.std() * np.sqrt(252)), "sharpe 不对"
assert np.isclose(_rep["max_drawdown"], 0.88 / 1.1 - 1), f"max_drawdown 应为 -20%，你的是 {_rep['max_drawdown']}"
assert np.isclose(_rep["win_rate"], 4 / 6), "win_rate 不对"
assert np.isclose(_rep["calmar"], _rep["ann_return"] / 0.2), "calmar 不对"
_rep2 = perf_report(pd.Series([-0.1, 0.05, 0.02]))
assert np.isclose(_rep2["max_drawdown"], -0.1), "第一天就亏 10% 时最大回撤应为 -10%（净值要包含起点 1）"
assert np.isclose(perf_report(pd.Series([0.01] * 12), periods=12)["ann_return"], 1.01 ** 12 - 1), "periods 参数没有生效"
print("✅ 全部检查通过")
