> 🎯 **本节目标**：会检查缺失、会用**不引入未来信息**的方式填补、会用 MAD / 分位数截断处理异常值，并能说清楚“数据错误”和“真实极端行情”的区别。

## 1. 理解：金融数据里的“脏”从哪来？

| 现象 | 典型原因 | 常见处理 |
|---|---|---|
| 价格缺失 | 停牌、数据源漏抓 | **前向填充** `ffill(limit=n)`：停牌期间价格就是停牌前的价格 |
| 成交量缺失 | 停牌 | 填 0（停牌就是没成交） |
| 价格突然 ×10 又恢复 | 录入错误（fat finger）、复权错误 | 识别后置为 NaN 再填补 |
| 因子值极端 | 小市值、财务异常 | **截断（winsorize）**：MAD 法或 1%/99% 分位数 |

⚠️ **两条红线（面试最爱挖坑）**

1. **回测里不能用 `bfill()` 或 `interpolate()` 填价格**：它们会用到“未来”的数据。比如 3 号缺失，用线性插值会用到 4 号的价格——3 号当天你根本不知道 4 号是多少。
2. **截断阈值要用当时可得的数据算**：横截面因子按“每一天”分别截断没问题；但时间序列上如果用全样本的分位数截断，就偷看了未来。

**MAD（中位数绝对偏差）为什么比 3σ 稳健？** 均值和标准差本身就会被异常值拉偏；中位数不会。
`MAD = median(|x - median(x)|)`，乘以 1.4826 后在正态分布下与标准差一致。

```python demo
import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
dates = pd.bdate_range("2023-01-02", periods=60)
close = 50 * np.exp(np.cumsum(rng.normal(0, 0.01, len(dates))))
df = pd.DataFrame({"close": close, "volume": rng.integers(1e5, 5e5, len(dates)).astype(float)}, index=dates)

# —— 人为埋入三种“脏数据” ——
df.iloc[10:13, :] = np.nan            # 停牌 3 天：价格、成交量都缺失
df.iloc[30, 0] = df.iloc[30, 0] * 10  # 录入错误：价格放大 10 倍
df.iloc[45, 1] = np.nan               # 只缺成交量

# 第一步永远是“看”：缺失统计
print("缺失个数：\n", df.isna().sum(), sep="")

# 第二步：用收益率的 MAD z-score 找异常跳变（价格本身有趋势，直接看价格不准）
ret = np.log(df["close"]).diff()
med = ret.median()
mad = (ret - med).abs().median() * 1.4826
z = (ret - med) / mad
print("\n|z| > 8 的日期：", list(z[z.abs() > 8].index.strftime("%Y-%m-%d")))
# 注意：一次录入错误会在“当天”和“第二天”各造成一次跳变

# 第三步：修复
clean = df.copy()
bad_day = df.index[30]
clean.loc[bad_day, "close"] = np.nan                 # 错误数据 → 先置空
clean["close"] = clean["close"].ffill(limit=5)       # 价格：前向填充，最多填 5 天
clean["volume"] = clean["volume"].fillna(0)          # 成交量：缺失视为 0
show(clean.iloc[8:15])
print("修复后缺失：", int(clean.isna().sum().sum()))

# 对比：插值会用到未来（3 个停牌日被“平滑”成了往后价格的方向）
print("\n停牌期 ffill 值：", clean["close"].iloc[10:13].round(2).tolist())
print("停牌期 interpolate 值（❌有未来信息）：", df["close"].interpolate().iloc[10:13].round(2).tolist())
```

```quiz
{"q": "回测中某股票停牌 3 天，价格缺失。哪种填充方式**不会**引入未来信息？", "options": ["df.bfill()", "df.interpolate()", "df.ffill()", "用整段数据的均值填充"], "answer": 2, "explain": "`ffill` 只用过去的值。bfill / interpolate / 全样本均值都用到了缺失日之后的数据。"}
```

```quiz
{"q": "一组数据里有一个极端值，下面哪个统计量**最不受**它影响？", "options": ["均值", "标准差", "中位数", "最大值"], "answer": 2, "explain": "中位数和 MAD 是稳健统计量，这就是 MAD 截断比 3σ 截断更常用的原因。"}
```

```quiz
{"q": "某天价格被录成了 10 倍，第二天又恢复正常。用收益率 z-score 检测，会在几天上看到异常？", "options": ["0 天", "1 天", "2 天（错误当天和恢复当天）", "整个月"], "answer": 2, "explain": "当天涨了约 +230%（对数收益 ln10），第二天又跌回来。看到“一正一负成对出现的巨大跳变”，大概率是数据错误而不是真实行情。"}
```

## 2. 仿写：调参看效果

按 TODO 修改，观察结果变化。

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
# 一个“因子”横截面：100 只股票，大部分正常，混入 3 个极端值
factor = pd.Series(rng.normal(0, 1, 100), index=[f"S{i:03d}" for i in range(100)])
factor.iloc[[5, 20, 77]] = [15.0, -12.0, 30.0]

# 方法 1：3σ 截断
mu, sd = factor.mean(), factor.std()
clip_3sigma = factor.clip(mu - 3 * sd, mu + 3 * sd)

# 方法 2：分位数截断（winsorize）
# TODO 1：把 1%/99% 改成 2.5%/97.5%，看看被截掉的点有什么变化
lo, hi = factor.quantile([0.01, 0.99])
clip_q = factor.clip(lo, hi)

# 方法 3：MAD 截断
# TODO 2：把 n=3 改成 n=5，对比上下限
n = 3
med = factor.median()
mad = (factor - med).abs().median() * 1.4826
clip_mad = factor.clip(med - n * mad, med + n * mad)

result = pd.DataFrame({"原始": factor, "3σ": clip_3sigma, "分位数": clip_q, "MAD": clip_mad})
show(result.iloc[[5, 20, 77, 0, 1]])
print("3σ 上限 =", round(mu + 3 * sd, 2), "（被异常值撑大了！）| MAD 上限 =", round(med + n * mad, 2))
```

## 3. 手写挑战

实现两个清洗中最常用的工具函数：

1. `mad_clip(s, n=3.0)`：对 Series 做 MAD 截断，上下限为 `median ± n × 1.4826 × MAD`，返回新的 Series（不要修改原数据）。
2. `missing_report(df)`：返回一个 DataFrame，索引为原 df 的列名，包含两列 `n_missing`（缺失个数，int）与 `pct_missing`（缺失比例，0~1），按 `n_missing` **从大到小**排序。

```python challenge
import numpy as np
import pandas as pd

def mad_clip(s, n=3.0):
    # 你的代码
    pass

def missing_report(df):
    # 你的代码
    pass
```

```python check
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
```

```python solution
import numpy as np
import pandas as pd

def mad_clip(s, n=3.0):
    med = s.median()
    mad = (s - med).abs().median() * 1.4826
    return s.clip(lower=med - n * mad, upper=med + n * mad)

def missing_report(df):
    n_missing = df.isna().sum()
    rep = pd.DataFrame({"n_missing": n_missing.astype(int), "pct_missing": n_missing / len(df)})
    return rep.sort_values("n_missing", ascending=False)

print(mad_clip(pd.Series([1.0, 2, 3, 100])))
print(missing_report(pd.DataFrame({"a": [1, None], "b": [None, None]})))
```

## 面试高频问答

- **Q：停牌股票的缺失怎么处理？** —— 价格前向填充（停牌期间按停牌前价格估值），成交量填 0；回测里停牌日**不能交易**（买不进卖不出），这一点在回测单元会再遇到。
- **Q：异常值是删除还是截断？** —— 先判断是**数据错误**（修正或置空）还是**真实极端值**（保留，但建模前对因子做截断，防止一个点主导模型）。样本本来就少时，删除会损失信息。
- **Q：为什么不用 `interpolate`？** —— 线性插值使用了缺失点之后的数据，属于前视偏差；只在做纯展示、不做预测/回测时可以用。

> ✅ **下一步**：日线行情和季度财报频率不同、发布时间也不同，怎么拼在一起又不偷看未来？下一节讲时间对齐。
