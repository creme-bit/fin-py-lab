> 🎯 **本节目标**：用 Numpy 生成一段可复现的模拟行情，掌握 Pandas 时间索引的切片、重采样和收益率计算。
> 这是后面所有课程的“数据工厂”。面试 coding 题里 80% 都从“给你一张行情表”开始。

## 1. 理解：为什么用模拟数据？

真实行情要下载、要清洗、还有版权问题。学习阶段用**带随机种子的模拟数据**有三个好处：

- **可复现**：`np.random.default_rng(42)` 固定种子，每次运行结果一样，方便对答案；
- **可控**：想要什么缺陷（缺失、异常、信号）就人为埋什么，验证代码有没有抓到；
- **小规模**：几百行数据，浏览器里一秒跑完。

模拟股价最常用的模型是**几何布朗运动**：每天的对数收益率 `r_t ~ N(μ, σ²)`，价格 `P_t = P_0 · exp(r_1 + … + r_t)`。

两种收益率要分清（面试必问）：

| | 简单收益率 | 对数收益率 |
|---|---|---|
| 公式 | `P_t / P_{t-1} - 1` | `ln(P_t / P_{t-1})` |
| 跨**时间**可加 | ❌（要连乘） | ✅（直接相加） |
| 跨**资产**可加（组合收益） | ✅（按权重加权） | ❌ |

```python demo
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)                       # 固定随机种子 → 结果可复现
dates = pd.bdate_range("2023-01-02", periods=250)     # 250 个工作日 ≈ 1 年交易日
log_ret = rng.normal(loc=0.0003, scale=0.015, size=len(dates))
close = 100 * np.exp(np.cumsum(log_ret))              # 几何布朗运动

df = pd.DataFrame({"close": close}, index=dates)
df.index.name = "date"
df["volume"] = rng.integers(1_000_000, 5_000_000, size=len(dates))

print("索引类型:", type(df.index).__name__, "| 行数:", len(df))
show(df.head())

# —— 时间索引的三种常用操作 ——
print("2023 年 3 月共有交易日：", len(df.loc["2023-03"]))           # 1) 按字符串切片
weekly = df["close"].resample("W-FRI").last()                       # 2) 重采样为周频（取每周五收盘）
print("周频数据条数：", len(weekly))

df["ret"] = df["close"].pct_change()                                # 3) 简单收益率
df["log_ret"] = np.log(df["close"]).diff()                          #    对数收益率
show(df.head())
print("对数收益率全年相加 =", round(df["log_ret"].sum(), 4),
      " | 用首尾价格算 =", round(np.log(df["close"].iloc[-1] / df["close"].iloc[0]), 4))
```

```quiz
{"q": "这段代码会打印什么？", "code": "import pandas as pd\ns = pd.Series([10, 11, 12.1])\nprint(s.pct_change().round(2).tolist())", "options": ["[0.1, 0.1]", "[nan, 0.1, 0.1]", "[0.0, 0.1, 0.1]", "[0.1, 0.1, nan]"], "answer": 1, "explain": "第一天没有前一天可比，所以是 NaN；之后每天都涨了 10%。"}
```

```quiz
{"q": "`pd.bdate_range` 生成的日期包括哪些？", "options": ["所有自然日", "周一到周五（不剔除法定节假日）", "中国 A 股真实交易日", "只有每月最后一个交易日"], "answer": 1, "explain": "bdate = business day，只剔除周末。真实交易日历要用交易所日历数据，模拟阶段用工作日近似即可。"}
```

```quiz
{"q": "为什么 `df['close'].pct_change()` 的第一个值是 NaN？", "options": ["数据有缺失", "第一天没有前一天的价格可以比较", "Pandas 的 bug", "因为随机种子"], "answer": 1, "explain": "收益率需要 t-1 的价格。**不要**随手 `fillna(0)` 或删掉——后面算因子时要清楚 NaN 来自哪里。"}
```

```quiz
{"q": "要计算一个“50% 股票 A + 50% 股票 B”组合的当日收益，应该用哪种收益率加权？", "options": ["对数收益率", "简单收益率", "两种都可以", "都不行，必须用价格"], "answer": 1, "explain": "组合当日收益 = Σ 权重 × 各资产**简单**收益率。对数收益率适合跨时间累加，不适合跨资产加权。"}
```

## 2. 仿写：两只股票 + 周收益

照着上面的示例，按注释里的 TODO 修改后运行。目标是**改得动**，不是从零写。

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
dates = pd.bdate_range("2023-01-02", periods=250)

# TODO 1：生成两只股票。A：日波动 1%；B：日波动 2.5%（把 scale 改成不同的值）
ret_a = rng.normal(0.0003, 0.010, len(dates))
ret_b = rng.normal(0.0003, 0.010, len(dates))

prices = pd.DataFrame({
    "A": 100 * np.exp(np.cumsum(ret_a)),
    "B": 100 * np.exp(np.cumsum(ret_b)),
}, index=dates)

# TODO 2：把周频改成月频（提示：月末用 "ME"）
weekly = prices.resample("W-FRI").last()
weekly_ret = weekly.pct_change().dropna()

show(weekly_ret.head())
print("年化波动率（日收益 std × √252）：")
print((prices.pct_change().std() * np.sqrt(252)).round(3))
```

## 3. 手写挑战

不看上面的代码，独立实现两个函数（写完点「🧪 提交检查」）：

1. `make_prices(n_days, mu, sigma, seed, start=100.0)`：返回 DataFrame，索引为从 2023-01-02 开始的 `n_days` 个工作日，只有一列 `close`。**第一天收盘价恰好等于 `start`**（所以只需要 `n_days - 1` 个随机收益）。
2. `weekly_returns(close)`：输入收盘价 Series，返回按周五重采样后的周收益率（去掉第一个 NaN）。

```python challenge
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
```

```python check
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
```

```python solution
import numpy as np
import pandas as pd

def make_prices(n_days, mu, sigma, seed, start=100.0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2023-01-02", periods=n_days)
    log_ret = np.concatenate([[0.0], rng.normal(mu, sigma, n_days - 1)])  # 第一天收益为 0
    close = start * np.exp(np.cumsum(log_ret))
    return pd.DataFrame({"close": close}, index=dates)

def weekly_returns(close):
    return close.resample("W-FRI").last().pct_change().dropna()

df = make_prices(120, 0.0005, 0.02, seed=1)
print(df.head())
print(weekly_returns(df["close"]).head())
```

## 面试高频问答

- **Q：简单收益率和对数收益率的区别？什么时候用哪个？** —— 对数收益跨时间可加、近似正态，适合建模和累计；简单收益跨资产可加，适合算组合收益和展示。
- **Q：日波动率怎么年化？** —— 乘以 √252（假设收益独立同分布）。周频乘 √52，月频乘 √12。
- **Q：`resample` 和 `rolling` 区别？** —— `resample` 改变频率（日→周，行数变少）；`rolling` 不改频率，在每个时点上看过去 N 行（行数不变）。

> ✅ **下一步**：真实数据一定“脏”。下一节我们往这份干净数据里埋缺失和异常，再把它们抓出来。
