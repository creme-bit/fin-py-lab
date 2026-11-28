# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def make_dataset(close, horizon=5):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_rng = np.random.default_rng(3)
_d = pd.bdate_range("2023-01-02", periods=150)
_c = pd.Series(10 * np.exp(np.cumsum(_rng.normal(0, 0.02, 150))), index=_d)
_ds = make_dataset(_c, horizon=5)
assert isinstance(_ds, pd.DataFrame), "应返回 DataFrame"
assert list(_ds.columns) == ["mom_5", "mom_20", "vol_20", "y"], f"列名/顺序不对：{list(_ds.columns)}"
assert not _ds.isna().any().any(), "不应含 NaN"
assert _ds.index[0] == _d[20], "第一个样本应是第 21 个交易日（mom_20 / vol_20 预热 20 天）"
assert _ds.index[-1] == _d[-6], "最后一个样本应是倒数第 6 天——最后 5 天没有未来收益，必须删除而不是标成 0"
_t = _d[60]
assert _ds.loc[_t, "y"] == int(_c.iloc[65] / _c.iloc[60] - 1 > 0), "标签计算不对"
assert np.isclose(_ds.loc[_t, "mom_20"], _c.iloc[60] / _c.iloc[40] - 1), "mom_20 计算不对"
assert _ds["y"].dtype.kind == "i", "y 应为 int 类型"
assert len(make_dataset(_c, horizon=10)) == len(_ds) - 5, "horizon 参数没有生效"
print("✅ 全部检查通过")
