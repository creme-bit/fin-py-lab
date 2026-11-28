> 🎯 **本节目标**：把**日频行情**和**季度财报**正确拼在一起。核心一句话：**用“公告日”，不要用“报告期”**；工具是 `pd.merge_asof`。

## 1. 理解：报告期 ≠ 你知道它的日子

一季报的**报告期**是 3 月 31 日，但上市公司通常 4 月下旬才**公告**。如果你在 4 月 1 日的特征里就用了一季报的 EPS，就等于提前 20 多天知道了财报——这就是最常见、也最隐蔽的**前视偏差**之一。

正确的做法：每个交易日，只能看到“**截至当天已经公告**”的最新一期财报。这正是 `merge_asof(direction="backward")` 做的事：对左表每一行，在右表里找**不晚于它**的最近一行。

再严格一点：如果公告在**盘后**发布，当天收盘前你也用不了，要再**滞后 1 个交易日**。

```python demo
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
```

```quiz
{"q": "`pd.merge_asof(left, right, on=..., direction='backward')` 对左表每一行做什么？", "options": ["找右表里时间完全相等的行", "找右表里时间不晚于它的最近一行", "找右表里时间晚于它的最近一行", "随机匹配"], "answer": 1, "explain": "backward = 往过去找最近的一条。用于“截至当天已知的最新信息”，正好防止前视。另外两张表都必须按 key **排好序**。"}
```

```quiz
{"q": "2023 年一季报（报告期 3-31）在 4-27 盘后公告。在 4-27 当天收盘前做交易决策时，能用它吗？", "options": ["能，报告期已经过了", "能，当天公告了", "不能，最早 4-28 才能用", "不能，要等到半年报"], "answer": 2, "explain": "盘后公告意味着当天交易时段内还不知道，严谨的做法是滞后 1 个交易日使用。"}
```

```quiz
{"q": "股票 A 和 B 交易日不同（B 有停牌）。要算两者的相关系数，下面哪种处理最合理？", "options": ["outer join 后把 B 的缺失填 0 收益", "直接按位置对齐（忽略日期）", "inner join 取共同日期", "outer join 后用 bfill 填充"], "answer": 2, "explain": "按位置对齐会错配日期；bfill 有未来信息；填 0 收益在某些场景可行（停牌当天收益确实为 0），但算相关性时 inner join 最干净。"}
```

## 2. 仿写：加入盘后公告的 1 天滞后

```python mimic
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
```

## 3. 手写挑战

实现 `align_fundamental(daily, fund, lag_days=1)`：

- `daily`：以日期为索引（DatetimeIndex）的 DataFrame，有一列 `close`；
- `fund`：有 `ann_date`（公告日）和 `eps` 两列，**可能没排序**；
- 返回：`daily` 的副本，新增一列 `eps`，在每个交易日取“`ann_date + lag_days` 个工作日”之后可用的最新 EPS；还没有可用财报的日期为 NaN。索引保持与 `daily` 相同。

```python challenge
import numpy as np
import pandas as pd

def align_fundamental(daily, fund, lag_days=1):
    # 提示：reset_index → 计算可用日 → 排序 → merge_asof → set_index 回去
    pass
```

```python check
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
```

```python solution
import numpy as np
import pandas as pd

def align_fundamental(daily, fund, lag_days=1):
    left = daily.copy()
    idx_name = left.index.name or "date"
    left = left.rename_axis(idx_name).reset_index()
    f = fund.copy()
    f["usable_date"] = f["ann_date"] + pd.offsets.BDay(lag_days)
    f = f.sort_values("usable_date")[["usable_date", "eps"]]
    out = pd.merge_asof(left.sort_values(idx_name), f, left_on=idx_name, right_on="usable_date", direction="backward")
    out = out.drop(columns="usable_date").set_index(idx_name)
    out.index.name = daily.index.name
    return out

_d = pd.DataFrame({"close": [1.0, 2, 3]}, index=pd.bdate_range("2023-04-26", periods=3))
print(align_fundamental(_d, pd.DataFrame({"ann_date": pd.to_datetime(["2023-04-26"]), "eps": [0.3]})))
```

## 面试高频问答

- **Q：用财务数据做因子要注意什么？** —— 用公告日而非报告期；考虑盘后公告的滞后；注意财报**更正/重述**（用当时的版本，即 point-in-time 数据）。
- **Q：宏观数据（CPI、PMI）怎么对齐？** —— 一样，看**发布日**。3 月的 CPI 往往 4 月中旬才发布。
- **Q：`merge_asof` 的前提条件？** —— 两张表都按 key 升序排序；多股票时用 `by="code"` 参数分组匹配。

> ✅ **下一步**：数据干净、对齐了，开始造因子——动量和波动率。
