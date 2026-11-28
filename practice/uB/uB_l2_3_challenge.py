# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def backtest(close, position, cost=0.001):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_d = pd.bdate_range("2023-01-02", periods=6)
_c = pd.Series([10, 11, 12.1, 11.495, 11.495, 12.6445], index=_d)
_p = pd.Series([1, 1, 1, 0, -1, -1], index=_d, dtype=float)
_bt = backtest(_c, _p, cost=0.01)
assert isinstance(_bt, pd.DataFrame), "应返回 DataFrame"
assert list(_bt.columns) == ["ret", "position", "turnover", "strat_ret", "nav"], f"列名/顺序不对：{list(_bt.columns)}"
assert np.allclose(_bt["ret"], [0, 0.1, 0.1, -0.05, 0, 0.1]), "ret 计算不对（第一天应为 0）"
assert np.allclose(_bt["turnover"], [1, 0, 0, 1, 1, 0]), "turnover 不对：第一天 = |首日仓位|，之后 = |仓位变化|"
assert np.allclose(_bt["strat_ret"], [-0.01, 0.1, 0.1, -0.01, -0.01, -0.1]), "strat_ret = position*ret - cost*turnover"
assert np.isclose(_bt["nav"].iloc[-1], np.prod(1 + np.array([-0.01, 0.1, 0.1, -0.01, -0.01, -0.1]))), "nav 应为 (1+strat_ret) 的累乘"
assert np.isclose(backtest(_c, _p, cost=0)["nav"].iloc[2], 1.21), "无成本时前三天净值应为 1.21"
print("✅ 全部检查通过")
