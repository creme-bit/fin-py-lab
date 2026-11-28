# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def strategy_returns(close, fast, slow):
    """已给出：多空均线策略日收益（无成本）。"""
    pos = np.sign(close.rolling(fast).mean() - close.rolling(slow).mean()).shift(1).fillna(0)
    return pos * close.pct_change().fillna(0)

def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else -np.inf

def walk_forward_select(close, grid, train_len, test_len):
    oos_parts, chosen = [], []
    # 你的代码
    return None, chosen


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_rng = np.random.default_rng(77)
_n = 700
_c = pd.Series(100 * np.exp(np.cumsum(_rng.normal(0, 0.012, _n))), index=pd.bdate_range("2020-01-02", periods=_n))
_grid = [(5, 20), (10, 40), (20, 60)]
_oos, _ch = walk_forward_select(_c, _grid, train_len=250, test_len=100)
assert isinstance(_oos, pd.Series), "oos_returns 应为 Series"
assert len(_oos) == _n - 250 and _oos.index[0] == _c.index[250] and _oos.index[-1] == _c.index[-1], "样本外收益应覆盖第 250 天到最后一天"
assert _oos.index.is_unique, "样本外片段不应重叠"
assert len(_ch) == 5, f"应有 5 个窗口（450 天 / 每段 100 天，最后一段 50 天），实际 {len(_ch)}"
_sh0 = {p: sharpe(strategy_returns(_c, *p).iloc[0:250]) for p in _grid}
_best0 = max(_sh0, key=_sh0.get)
assert _ch[0][0] == _c.index[250] and tuple(_ch[0][1:]) == _best0, f"第一个窗口应选 {_best0}，你选了 {_ch[0]}"
assert np.allclose(_oos.iloc[:100], strategy_returns(_c, *_best0).iloc[250:350]), "第一段样本外收益应来自选中的参数"
_c2 = _c.copy(); _c2.iloc[450:] *= np.exp(np.cumsum(_rng.normal(0, 0.05, _n - 450)))   # 篡改第 450 天之后的价格
_oos2, _ = walk_forward_select(_c2, _grid, train_len=250, test_len=100)
assert np.allclose(_oos.iloc[:200], _oos2.iloc[:200]), "篡改未来价格不应改变之前的样本外收益——你的实现有前视！"
print("✅ 全部检查通过，各窗口选参：", [(str(d.date()), f, s) for d, f, s in _ch])
