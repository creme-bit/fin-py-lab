# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def align_fundamental(daily, fund, lag_days=1):
    # 提示：reset_index → 计算可用日 → 排序 → merge_asof → set_index 回去
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_dates = pd.bdate_range("2023-04-03", "2023-09-29")
_daily = pd.DataFrame({"close": np.arange(len(_dates), dtype=float)}, index=_dates)
_daily.index.name = "date"
_fund = pd.DataFrame({"ann_date": pd.to_datetime(["2023-08-25", "2023-04-27"]), "eps": [0.55, 0.25]})  # 故意乱序
_out = align_fundamental(_daily, _fund, lag_days=1)
assert isinstance(_out, pd.DataFrame), "应返回 DataFrame"
assert "eps" in _out.columns and "close" in _out.columns, "应保留 close 并新增 eps"
assert _out.index.equals(_daily.index), "索引应与 daily 完全一致"
assert _out.loc["2023-04-27", "eps"] != _out.loc["2023-04-27", "eps"], "公告当天（lag=1）还不应该有 EPS（应为 NaN）"
assert _out.loc["2023-04-28", "eps"] == 0.25, "公告后一个交易日应可用 0.25"
assert _out.loc["2023-08-25", "eps"] == 0.25, "8-25 公告当天仍应是旧值 0.25"
assert _out.loc["2023-08-28", "eps"] == 0.55, "8-25 是周五，下一个工作日 8-28 才可用 0.55"
_out0 = align_fundamental(_daily, _fund, lag_days=0)
assert _out0.loc["2023-04-27", "eps"] == 0.25, "lag_days=0 时公告当天即可用"
assert "eps" not in _daily.columns, "不要修改传入的 daily"
print("✅ 全部检查通过")
