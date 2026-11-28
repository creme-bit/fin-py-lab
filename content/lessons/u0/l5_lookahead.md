> 🎯 **本节目标**：能列出 6 种最常见的前视偏差；亲手做一个“好得离谱”的假策略再修好它；手写一个**截断测试**，自动检查任意因子函数有没有偷看未来。

## 1. 理解：前视偏差（look-ahead bias）清单

> **定义**：在 t 时刻的决策里，用到了 t 时刻还无法知道的信息。回测结果会“好得离谱”，实盘立刻失效。

| # | 典型写法 | 为什么是泄露 | 正确写法 |
|---|---|---|---|
| 1 | 用 t 日收盘价算信号，并按 t 日收盘价成交 | 收盘价出来时已经收盘了 | 信号 `shift(1)`，t+1 日执行 |
| 2 | `bfill()` / `interpolate()` | 用了后面的值 | `ffill()` |
| 3 | 全样本 `(x - x.mean()) / x.std()` | 均值方差包含未来 | 横截面标准化，或滚动/扩展窗口 |
| 4 | `rolling(20, center=True)` | 窗口居中，包含未来 10 天 | 默认 `center=False` |
| 5 | 特征里混进了 `shift(-n)` | 负数 shift = 未来 | 只有**标签**可以用 `shift(-n)` |
| 6 | 财报按报告期对齐 | 公告前不可知 | 按公告日 + 滞后（上节课） |
| 7 | 只用**现在还活着**的股票回测 | 幸存者偏差：退市股被剔除 | 用当时的股票池 |

**截断测试（truncation test）**——最实用的自检方法：
如果一个因子没有前视，那么**只用截止到 t 的数据算出来的 t 日因子值**，必须等于**用全部数据算出来的 t 日因子值**。不相等 → 一定用了 t 之后的数据。

```python demo
import numpy as np
import pandas as pd

rng = np.random.default_rng(2024)
dates = pd.bdate_range("2022-01-03", periods=500)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(dates)))), index=dates)
ret = close.pct_change()

def sharpe(r):
    r = r.dropna()
    return r.mean() / r.std() * np.sqrt(252)

# 一个“神奇”策略：今天涨了就做多（信号用今天收盘价算出来）
signal = np.sign(ret)

leak = signal * ret                 # ❌ 今天的信号吃今天的收益 = 提前知道了今天涨跌
fixed = signal.shift(1) * ret       # ✅ 今天的信号，明天才能执行

print(f"❌ 泄露版夏普：{sharpe(leak):.2f}   （好得离谱 → 一定有问题）")
print(f"✅ 修正版夏普：{sharpe(fixed):.2f}   （随机游走上本来就不该赚钱）")

# —— 截断测试：只用到 cut 为止的数据 vs 用全部数据 ——
good_factor = lambda c: c / c.shift(20) - 1                               # 动量：无前视
bad_center  = lambda c: c.rolling(21, center=True).mean() / c - 1        # 居中窗口：有前视
bad_global  = lambda c: (c - c.mean()) / c.std()                         # 全样本标准化：有前视

cut = dates[300]
for name, f in [("动量", good_factor), ("居中均线", bad_center), ("全样本标准化", bad_global)]:
    full_val = f(close).loc[cut]
    trunc_val = f(close.loc[:cut]).iloc[-1]
    same = np.isclose(full_val, trunc_val, equal_nan=True)
    print(f"{name:<8} 全量算={full_val: .4f}  截断算={trunc_val: .4f}  →  {'✅ 无前视' if same else '❌ 有前视'}")
```

```quiz
{"q": "回测时某策略的年化夏普达到了 8 以上，最应该**先**做什么？", "options": ["赶紧加杠杆", "检查是否有前视偏差 / 数据泄露", "增加更多参数", "换一个更复杂的模型"], "answer": 1, "explain": "日频策略的真实夏普通常在 0.5~2 之间，超过 3 就该怀疑。面试时说出“先查前视偏差”是加分项。"}
```

```quiz
{"q": "下面哪个特征**含有**未来信息？", "options": ["close.rolling(20).mean()", "close.shift(1)", "close.shift(-5) / close - 1", "close.pct_change(5)"], "answer": 2, "explain": "`shift(-5)` 把 5 天后的价格挪到今天。它可以当**标签**（要预测的目标），但绝不能当特征。"}
```

```quiz
{"q": "截断测试的原理是？", "options": ["比较训练集和测试集的准确率", "无前视的因子在 t 日的值，不会因为追加 t 之后的数据而改变", "检查有没有 NaN", "计算因子的自相关"], "answer": 1, "explain": "追加未来数据后，过去的因子值变了，说明计算时用到了未来。"}
```

## 2. 仿写：找出并修复 3 处泄露

下面的特征工程流水线里藏着 3 个前视错误（标了 `# ?`）。逐个修复，然后运行底部的截断测试——全部显示 ✅ 才算改对。

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
dates = pd.bdate_range("2022-01-03", periods=300)
close = pd.Series(50 * np.exp(np.cumsum(rng.normal(0, 0.012, len(dates)))), index=dates)
close.iloc[[50, 51, 120]] = np.nan     # 几个停牌日

def build_features(c):
    c = c.interpolate()                                   # ? 泄露 1：缺失填充方式
    f = pd.DataFrame(index=c.index)
    f["ma_gap"] = c / c.rolling(10, center=True).mean() - 1   # ? 泄露 2：窗口位置
    f["mom_5"] = c / c.shift(5) - 1
    f["vol_z"] = (c.pct_change() - c.pct_change().mean()) / c.pct_change().std()  # ? 泄露 3：标准化方式
    return f
    # 提示：1 → ffill()；2 → 去掉 center=True；3 → 改用滚动 60 日均值与标准差：
    #       r = c.pct_change(); (r - r.rolling(60).mean()) / r.rolling(60).std()

cuts = dates[[50, 100, 180, 250]]   # 50 是停牌日
full = build_features(close)
for col in full.columns:
    ok = all(np.isclose(full.loc[t, col], build_features(close.loc[:t]).iloc[-1][col], equal_nan=True) for t in cuts)
    print(f"{col:<7}", "✅ 无前视" if ok else "❌ 有前视")
```

## 3. 手写挑战

实现 `truncation_test(factor_func, close, cut_dates)`：

- `factor_func`：输入价格 Series，输出同索引的因子 Series；
- 对每个 `cut` 日期，比较 `factor_func(close)` 在 `cut` 的值 与 `factor_func(close.loc[:cut])` 的最后一个值；
- 全部相等（用 `np.isclose(..., equal_nan=True)`，两个都是 NaN 视为相等）返回 `True`，否则返回 `False`。

```python challenge
import numpy as np
import pandas as pd

def truncation_test(factor_func, close, cut_dates):
    pass
```

```python check
_rng = np.random.default_rng(9)
_d = pd.bdate_range("2022-01-03", periods=200)
_c = pd.Series(30 * np.exp(np.cumsum(_rng.normal(0, 0.01, 200))), index=_d)
_cuts = _d[[30, 90, 150]]
assert truncation_test(lambda c: c / c.shift(10) - 1, _c, _cuts) is True, "动量因子无前视，应返回 True"
assert truncation_test(lambda c: c.pct_change().rolling(20).std(), _c, _cuts) is True, "滚动波动率无前视，应返回 True"
assert truncation_test(lambda c: c.rolling(11, center=True).mean(), _c, _cuts) is False, "居中窗口有前视，应返回 False"
assert truncation_test(lambda c: c / c.max(), _c, _cuts) is False, "除以全样本最大值有前视，应返回 False"
assert truncation_test(lambda c: c.shift(-1) / c - 1, _c, _cuts) is False, "shift(-1) 有前视，应返回 False"
assert truncation_test(lambda c: c / c.shift(500) - 1, _c, _cuts) is True, "全是 NaN 也算一致，应返回 True"
print("✅ 全部检查通过")
```

```python solution
import numpy as np
import pandas as pd

def truncation_test(factor_func, close, cut_dates):
    full = factor_func(close)
    for cut in cut_dates:
        full_val = full.loc[cut]
        trunc_val = factor_func(close.loc[:cut]).iloc[-1]
        if not np.isclose(full_val, trunc_val, equal_nan=True):
            return False
    return True

_c = pd.Series(np.arange(1, 101, dtype=float), index=pd.bdate_range("2023-01-02", periods=100))
print(truncation_test(lambda c: c / c.shift(5) - 1, _c, _c.index[[20, 60]]))   # True
print(truncation_test(lambda c: c / c.mean(), _c, _c.index[[20, 60]]))          # False
```

## 面试高频问答

- **Q：列举几种回测中的偏差。** —— 前视偏差、幸存者偏差、数据窥探（过度调参）、交易成本/滑点忽略、流动性假设（停牌涨跌停无法成交）。
- **Q：怎么系统性地防止前视？** —— ① 所有特征只用 `shift(≥0)` 和左对齐窗口；② 信号统一 `shift(1)` 再与收益相乘；③ 财务数据按公告日对齐；④ 截断测试做单元测试；⑤ 机器学习用时序切分（下一单元）。
- **Q：标签可以用未来数据吗？** —— 可以，标签本来就是“要预测的未来”。但标签窗口会和训练/测试边界重叠，切分时要留 **gap**（单元 A 第 2 节）。

> 🎉 **前置单元完成！** 你已经掌握了金融数据处理的地基。后面遇到 Pandas 卡壳，随时回来复习。下一站：单元 A · 树模型。
