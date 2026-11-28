> 🎯 **本节目标**：在“日期 × 股票”的宽表上构造**动量**和**波动率**两个经典因子，并做**横截面标准化**。这是量化研究岗笔试最常见的 Pandas 题型。

## 1. 理解：因子 = 每天给每只股票打一个分

**因子**就是在每个时点 t，用 **t 及以前**的数据给每只股票算一个数，用来预测**未来**收益的相对高低。

金融数据常见两种形态，要能互相转换：

- **宽表（wide）**：行是日期，列是股票代码，适合向量化计算（`rolling`、`shift` 一行搞定所有股票）；
- **长表（long）**：每行是 (日期, 股票, 值)，适合喂给机器学习模型。`stack()` / `unstack()` 互转。

两个经典因子：

| 因子 | 定义 | 直觉 |
|---|---|---|
| 动量 `mom_N` | `close_t / close_{t-N} - 1` | 过去涨得多的，未来可能继续涨（中期动量） |
| 跳过近期的动量 | `close_{t-skip} / close_{t-skip-N} - 1` | 最近几天常有**短期反转**，学术上常跳过最近 1 个月 |
| 波动率 `vol_N` | 过去 N 天日收益的标准差 × √252 | 低波动异象：低波动股票长期风险调整后收益更好 |

**横截面标准化**：每天在所有股票之间做 z-score：`(x - 当天均值) / 当天标准差`，消除不同日期的量纲差异。注意是**按行**（`axis=1`）。

```python demo
import numpy as np
import pandas as pd

rng = np.random.default_rng(10)
dates = pd.bdate_range("2023-01-02", periods=160)
codes = [f"S{i:02d}" for i in range(8)]
vols = np.linspace(0.008, 0.03, len(codes))                    # 每只股票波动不同
rets = rng.normal(0.0002, vols, size=(len(dates), len(codes)))
close = pd.DataFrame(100 * np.exp(np.cumsum(rets, axis=0)), index=dates, columns=codes)

daily_ret = close.pct_change()

mom_20 = close / close.shift(20) - 1                            # 20 日动量
mom_60_skip5 = close.shift(5) / close.shift(65) - 1             # 60 日动量，跳过最近 5 天
vol_20 = daily_ret.rolling(20).std() * np.sqrt(252)             # 20 日年化波动率

# 横截面 z-score：每一行（每一天）单独标准化
z_mom = mom_20.sub(mom_20.mean(axis=1), axis=0).div(mom_20.std(axis=1), axis=0)
# 横截面排名（0~1），对异常值更稳健
rank_mom = mom_20.rank(axis=1, pct=True)

print("最后一天各股票 20 日动量：")
show(pd.DataFrame({"mom_20": mom_20.iloc[-1], "z": z_mom.iloc[-1], "rank": rank_mom.iloc[-1], "vol_20": vol_20.iloc[-1]}))
print("每行 z-score 均值≈0、标准差≈1：", round(z_mom.iloc[-1].mean(), 6), round(z_mom.iloc[-1].std(), 6))

# 宽表 → 长表（机器学习的输入格式）
long = pd.DataFrame({"mom_20": mom_20.unstack(), "vol_20": vol_20.unstack()})  # 索引为 (code, date)
long = long.swaplevel().sort_index().dropna()
long.index.names = ["date", "code"]
show(long.head(6))
print("前 20 行动量为 NaN（窗口没攒够），这是正常的，不要填 0：", int(mom_20.iloc[:20].isna().all(axis=1).sum()), "行")
```

```quiz
{"q": "`close / close.shift(20) - 1` 在第 t 天的值，用到了哪些天的价格？", "options": ["t-20 和 t", "t 和 t+20", "t-19 到 t+1", "只有 t"], "answer": 0, "explain": "`shift(20)` 把 20 天前的价格挪到今天这一行。它只用了过去和当天的数据，所以 t 日收盘后可以算出来，用于 t+1 日交易。"}
```

```quiz
{"q": "要对因子宽表（行=日期，列=股票）做**横截面** z-score，均值应该怎么算？", "options": ["factor.mean()（按列，每只股票一个均值）", "factor.mean(axis=1)（按行，每天一个均值）", "factor.values.mean()（全表一个均值）", "factor.rolling(20).mean()"], "answer": 1, "explain": "横截面 = 同一天、不同股票之间比较，所以按行（axis=1）。按列是时间序列标准化，而且用全样本均值会引入未来信息。"}
```

```quiz
{"q": "为什么很多动量因子要“跳过最近一段时间”（skip）？", "options": ["为了减少计算量", "最近几天常出现短期反转，会污染中期动量信号", "交易所规定", "因为最近的数据不准确"], "answer": 1, "explain": "经典的 12-1 月动量就是跳过最近 1 个月。短期反转与中期动量方向相反，混在一起会削弱信号。"}
```

## 2. 仿写：加一个短期反转因子

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(11)
dates = pd.bdate_range("2023-01-02", periods=120)
codes = ["A", "B", "C", "D", "E"]
close = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.015, (len(dates), len(codes))), axis=0)),
                     index=dates, columns=codes)

# TODO 1：把窗口改成 40 天、跳过最近 3 天：close.shift(3) / close.shift(43) - 1
mom = close / close.shift(20) - 1

# TODO 2：构造 5 日短期反转因子 rev_5 = -(close / close.shift(5) - 1)（涨得多 → 分低）
rev_5 = None

# TODO 3：把 rev_5 也加进下面的对比表
table = pd.DataFrame({"mom": mom.iloc[-1]})
show(table.round(4))
print("两个因子在最后一天的横截面相关性（实现 rev_5 后再算）：",
      None if rev_5 is None else round(mom.iloc[-1].corr(rev_5.iloc[-1]), 3))
```

## 3. 手写挑战

在宽表 `close`（行=日期、列=股票）上实现：

1. `momentum(close, window=20, skip=0)`：`close_{t-skip} / close_{t-skip-window} - 1`
2. `volatility(close, window=20)`：日**简单**收益率的 `window` 日滚动标准差 × √252
3. `cs_zscore(factor)`：横截面（每行）z-score，标准差用 Pandas 默认的样本标准差（ddof=1）

```python challenge
import numpy as np
import pandas as pd

def momentum(close, window=20, skip=0):
    pass

def volatility(close, window=20):
    pass

def cs_zscore(factor):
    pass
```

```python check
_rng = np.random.default_rng(5)
_c = pd.DataFrame(50 * np.exp(np.cumsum(_rng.normal(0, 0.02, (80, 4)), axis=0)),
                  index=pd.bdate_range("2023-01-02", periods=80), columns=list("WXYZ"))
_m = momentum(_c, 10, 2)
assert isinstance(_m, pd.DataFrame) and _m.shape == _c.shape, "momentum 应返回同形状 DataFrame"
assert np.isclose(_m.iloc[50, 1], _c.iloc[48, 1] / _c.iloc[38, 1] - 1), "momentum 公式不对：close.shift(skip)/close.shift(skip+window)-1"
assert _m.iloc[:12].isna().all().all() and _m.iloc[12].notna().all(), "前 skip+window 行应为 NaN"
_v = volatility(_c, 15)
assert np.isclose(_v.iloc[40, 0], _c.iloc[26:41, 0].pct_change().iloc[1:].std() * np.sqrt(252)) or \
       np.isclose(_v.iloc[40, 0], _c.pct_change().iloc[26:41, 0].std() * np.sqrt(252)), "volatility 公式不对"
assert _v.iloc[:15].isna().all().all(), "窗口不满时应为 NaN（rolling 默认行为）"
_z = cs_zscore(_m)
_row = _z.iloc[60]
assert np.isclose(_row.mean(), 0, atol=1e-9) and np.isclose(_row.std(), 1), "每行 z-score 的均值应为 0、标准差应为 1"
assert _z.iloc[0].isna().all(), "全 NaN 的行应保持 NaN"
print("✅ 全部检查通过")
```

```python solution
import numpy as np
import pandas as pd

def momentum(close, window=20, skip=0):
    return close.shift(skip) / close.shift(skip + window) - 1

def volatility(close, window=20):
    return close.pct_change().rolling(window).std() * np.sqrt(252)

def cs_zscore(factor):
    mean = factor.mean(axis=1)
    std = factor.std(axis=1)
    return factor.sub(mean, axis=0).div(std, axis=0)

_c = pd.DataFrame({"A": np.linspace(10, 12, 30), "B": np.linspace(10, 9, 30)}, index=pd.bdate_range("2023-01-02", periods=30))
print(cs_zscore(momentum(_c, 5)).tail(3))
```

## 面试高频问答

- **Q：横截面标准化和时间序列标准化的区别？** —— 横截面：同一天不同股票之间比较，用于选股排序；时间序列：同一股票不同时间比较，需要用**滚动/扩展窗口**，不能用全样本均值方差（前视）。
- **Q：z-score 和 rank 标准化怎么选？** —— rank 对异常值更稳健、分布均匀；z-score 保留了相对距离信息。实务中常“先 MAD 截断，再 z-score”或者直接用 rank。
- **Q：因子算出来之后怎么判断有没有用？** —— 看 **IC**（因子与下期收益的相关系数）、分组收益是否单调——单元 A 第 3 节会手写。

> ✅ **下一步**：把本单元最重要的意识——“不偷看未来”——系统化成一个可以自动检查的工具。
