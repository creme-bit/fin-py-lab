# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def make_prices(n_days, mu, sigma, seed, start=100.0):
    # 你的代码：生成对数收益 → 累加 → 指数 → 乘以 start
    pass

def weekly_returns(close):
    # 你的代码
    pass

df = make_prices(120, 0.0005, 0.02, seed=1)
print(df.head() if df is not None else "还没实现")


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_df = make_prices(120, 0.0005, 0.02, seed=1)
assert isinstance(_df, pd.DataFrame), "make_prices 应该返回 DataFrame"
assert list(_df.columns) == ["close"], "只应有一列 close"
assert len(_df) == 120, f"应有 120 行，实际 {len(_df)}"
assert isinstance(_df.index, pd.DatetimeIndex), "索引应是 DatetimeIndex"
assert _df.index[0] == pd.Timestamp("2023-01-02"), "起始日应为 2023-01-02"
assert _df.index.dayofweek.max() <= 4, "不应包含周末"
assert abs(_df["close"].iloc[0] - 100.0) < 1e-9, "第一天收盘价应等于 start=100"
assert (_df["close"] > 0).all(), "价格必须为正"
_df2 = make_prices(120, 0.0005, 0.02, seed=1)
assert np.allclose(_df["close"], _df2["close"]), "相同种子应得到相同结果（用 default_rng(seed)）"
assert not np.allclose(make_prices(120, 0.0005, 0.02, seed=2)["close"], _df["close"]), "不同种子结果应不同"
_lr = np.log(_df["close"]).diff().dropna()
assert 0.01 < _lr.std() < 0.03, "对数收益的波动应接近 sigma=0.02"
_w = weekly_returns(_df["close"])
_ref = _df["close"].resample("W-FRI").last().pct_change().dropna()
assert isinstance(_w, pd.Series), "weekly_returns 应返回 Series"
assert len(_w) == len(_ref) and np.allclose(_w.values, _ref.values), "周收益计算不对：先 resample('W-FRI').last() 再 pct_change()"
print("✅ 全部检查通过")
