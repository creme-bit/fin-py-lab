# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(3)
dates = pd.bdate_range("2023-03-20", "2023-11-10")
daily = pd.DataFrame({"date": dates, "close": 20 * np.exp(np.cumsum(rng.normal(0, 0.012, len(dates))))})

# 季度财报：period_end 是报告期，ann_date 是公告日
fund = pd.DataFrame({
    "period_end": pd.to_datetime(["2022-12-31", "2023-03-31", "2023-06-30", "2023-09-30"]),
    "ann_date":   pd.to_datetime(["2023-03-28", "2023-04-27", "2023-08-25", "2023-10-30"]),
    "eps":        [0.80, 0.25, 0.55, 0.83],
})

# ❌ 错误做法：按报告期对齐 → 4 月初就“知道”了一季报
wrong = pd.merge_asof(daily, fund.sort_values("period_end"), left_on="date", right_on="period_end", direction="backward")

# ✅ 正确做法：按公告日对齐
right = pd.merge_asof(daily, fund.sort_values("ann_date"), left_on="date", right_on="ann_date", direction="backward")

cmp = pd.DataFrame({
    "date": daily["date"], "eps_错误(按报告期)": wrong["eps"], "eps_正确(按公告日)": right["eps"],
}).set_index("date")
show(cmp.loc["2023-03-29":"2023-04-28"].iloc[::4])   # 每 4 天抽一行看看
n_diff = (cmp.iloc[:, 0] != cmp.iloc[:, 1]).sum()
print(f"两种方法有 {n_diff} 个交易日的 EPS 不一致 —— 这些天错误做法都在“偷看未来”")

# 两张不同交易日历的表如何对齐：用 join / reindex，并明确缺失怎么处理
a = pd.Series([1.0, 2, 3, 4], index=pd.to_datetime(["2023-05-04", "2023-05-05", "2023-05-08", "2023-05-09"]), name="A")
b = pd.Series([10.0, 30, 40], index=pd.to_datetime(["2023-05-04", "2023-05-08", "2023-05-09"]), name="B")  # B 在 5 号停牌
print("\ninner join（只保留共同日期）:\n", pd.concat([a, b], axis=1, join="inner"), sep="")
print("\nouter + ffill（停牌沿用前值）:\n", pd.concat([a, b], axis=1).ffill(), sep="")
