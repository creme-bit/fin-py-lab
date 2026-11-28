# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

dates = pd.bdate_range("2023-04-20", "2023-05-10")
daily = pd.DataFrame({"date": dates, "close": np.linspace(10, 11, len(dates))})
fund = pd.DataFrame({
    "ann_date": pd.to_datetime(["2023-03-28", "2023-04-27"]),
    "eps": [0.80, 0.25],
})

# TODO：新增一列 usable_date = ann_date 往后推 1 个交易日
#       提示：fund["ann_date"] + pd.offsets.BDay(1)
fund["usable_date"] = fund["ann_date"]          # ← 改这里

# TODO：把 right_on 改成 "usable_date"
merged = pd.merge_asof(daily, fund.sort_values("ann_date"), left_on="date", right_on="ann_date", direction="backward")
show(merged.set_index("date").loc["2023-04-25":"2023-05-02"])
# 改对之后：4-27 当天 eps 仍是 0.80，4-28 起才变成 0.25
