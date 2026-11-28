# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def mad_clip(s, n=3.0):
    # 你的代码
    pass

def missing_report(df):
    # 你的代码
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_s = pd.Series([1.0, 2, 3, 4, 100, -50, 2.5, 3.5])
_r = mad_clip(_s, n=3)
_med = _s.median(); _mad = (_s - _med).abs().median() * 1.4826
assert isinstance(_r, pd.Series), "mad_clip 应返回 Series"
assert np.isclose(_r.max(), _med + 3 * _mad), "上限应为 median + n*1.4826*MAD"
assert np.isclose(_r.min(), _med - 3 * _mad), "下限应为 median - n*1.4826*MAD"
assert _s.iloc[4] == 100, "不要修改原始 Series（用 clip 返回新对象）"
assert np.isclose(_r.iloc[1], 2.0), "正常值不应被改变"
_df = pd.DataFrame({"a": [1, np.nan, 3, 4], "b": [np.nan, np.nan, np.nan, 1], "c": [1, 2, 3, 4]})
_m = missing_report(_df)
assert isinstance(_m, pd.DataFrame), "missing_report 应返回 DataFrame"
assert list(_m.columns) == ["n_missing", "pct_missing"], "列名应为 n_missing, pct_missing"
assert list(_m.index) == ["b", "a", "c"], "应按缺失数从大到小排序"
assert _m.loc["b", "n_missing"] == 3 and np.isclose(_m.loc["b", "pct_missing"], 0.75), "b 列应缺失 3 个、比例 0.75"
print("✅ 全部检查通过")
