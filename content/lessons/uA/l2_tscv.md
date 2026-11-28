> 🎯 **本节目标**：亲眼看到“随机打乱交叉验证”如何把一个**毫无预测能力**的模型评成 AUC 0.7；掌握时序切分、gap（embargo）与扩展 / 滚动窗口；最后手写一个和 sklearn `TimeSeriesSplit` 结果完全一致的切分函数。

## 1. 理解：为什么金融里**禁止随机 shuffle**？

普通机器学习假设样本**独立同分布**，随机 KFold 没问题。金融时序有两个特性会让它失效：

1. **特征高度自相关**：今天和昨天的 20 日动量几乎一样；
2. **标签窗口重叠**：t 日的标签是未来 20 天收益，t+1 日的标签和它有 19 天重叠。

随机打乱后，测试集里的某一天，它的“邻居”（前后几天）都在训练集里——特征几乎一样、标签几乎一样，模型只要**记住邻居**就能“预测”对。这叫**信息泄露**，测试分数虚高。

**正确做法：时序切分（walk-forward）**

```
fold 1: [训练......]  gap  [测试]
fold 2: [训练...............]  gap  [测试]
fold 3: [训练......................]  gap  [测试]
```

- 测试集永远在训练集**之后**；
- **gap / embargo**：训练集末尾和测试集开头之间空出 ≥ 标签周期 H 的距离，避免训练集最后几个样本的标签窗口伸进测试期；
- **扩展窗口**（expanding）：训练集越来越长；**滚动窗口**（rolling）：训练集长度固定，只用最近 N 天（适应市场风格变化）。

```python demo
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold, TimeSeriesSplit, cross_val_score
from sklearn.ensemble import HistGradientBoostingClassifier

rng = np.random.default_rng(7)
n, H = 1500, 20
dates = pd.bdate_range("2018-01-01", periods=n)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, n))), index=dates)   # 纯随机游走：不可预测！

# 两个缓慢变化、但与未来收益**毫无关系**的特征
x1, x2 = np.zeros(n), np.zeros(n)
for t in range(1, n):
    x1[t] = 0.99 * x1[t - 1] + rng.normal()
    x2[t] = 0.98 * x2[t - 1] + rng.normal()
feat = pd.DataFrame({"x1": x1, "x2": x2, "mom_20": close / close.shift(20) - 1}, index=dates)
fwd = close.shift(-H) / close - 1                                    # 未来 20 日收益（标签窗口重叠）
mask = fwd.notna() & feat.notna().all(axis=1)
X, y = feat[mask], (fwd[mask] > 0).astype(int)

model = HistGradientBoostingClassifier(max_iter=100, random_state=0)
auc_shuffle = cross_val_score(model, X, y, cv=KFold(5, shuffle=True, random_state=0), scoring="roc_auc")
auc_ts = cross_val_score(model, X, y, cv=TimeSeriesSplit(5, gap=H), scoring="roc_auc")
print(f"❌ 随机打乱 KFold  平均 AUC = {auc_shuffle.mean():.3f}   ← 在随机游走上“预测”成功？假象！")
print(f"✅ 时序切分+gap    平均 AUC = {auc_ts.mean():.3f}   ← 0.5 左右，才是真相")

# 画出时序切分的结构
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 2.6))
for k, (tr, te) in enumerate(TimeSeriesSplit(5, gap=H).split(X)):
    ax.barh(k, tr[-1] - tr[0] + 1, left=tr[0], color="#4c78a8")
    ax.barh(k, te[-1] - te[0] + 1, left=te[0], color="#f58518")
ax.set_yticks(range(5), [f"fold {k + 1}" for k in range(5)])
ax.set_xlabel("sample position (time ->)    blue = train   orange = test   blank = gap")
ax.invert_yaxis()
plt.tight_layout()
```

> 💡 图中标签用英文，是因为浏览器内的 Python 环境没有中文字体。本地运行想用中文，可设置 `plt.rcParams["font.sans-serif"] = ["SimHei"]`（Windows）或 `["PingFang SC"]`（Mac）。

### 多股票面板数据怎么切？

按**日期**切，而不是按行切。同一天的所有股票必须在同一侧，否则同一天的市场信息会同时出现在训练和测试里：

```python demo
import numpy as np
import pandas as pd

idx = pd.MultiIndex.from_product([pd.bdate_range("2023-01-02", periods=10), ["A", "B", "C"]], names=["date", "code"])
panel = pd.DataFrame({"x": np.arange(30)}, index=idx)

unique_dates = panel.index.get_level_values("date").unique().sort_values()
train_dates, test_dates = unique_dates[:6], unique_dates[7:]       # 中间空 1 天作为 gap
train = panel[panel.index.get_level_values("date").isin(train_dates)]
test = panel[panel.index.get_level_values("date").isin(test_dates)]
print("训练集最后日期:", train.index.get_level_values(0).max().date(), "| 测试集第一天:", test.index.get_level_values(0).min().date())
print("训练行数:", len(train), "测试行数:", len(test))
```

```quiz
{"q": "上面的实验里，特征和未来收益毫无关系，为什么随机 KFold 能得到 AUC≈0.7？", "options": ["模型找到了真实规律", "测试样本的时间邻居都在训练集中，特征和（重叠的）标签都高度相似，模型靠“记住邻居”作弊", "随机种子运气好", "AUC 计算错了"], "answer": 1, "explain": "这就是时序数据的信息泄露。面试官问“你怎么做交叉验证”，回答“KFold 随机打乱”基本直接挂。"}
```

```quiz
{"q": "标签是“未来 10 日收益”，训练集和测试集之间的 gap 至少应该是多少？", "options": ["0", "1 天", "10 天", "随便"], "answer": 2, "explain": "训练集最后一个样本的标签用到了它之后 10 天的价格；gap ≥ 10 才能保证这些价格不落在测试期。"}
```

```quiz
{"q": "相比扩展窗口，滚动窗口（固定长度训练集）的主要优点是？", "options": ["训练样本更多", "更能适应市场风格的变化（旧数据可能已失效）", "计算更复杂", "完全避免过拟合"], "answer": 1, "explain": "金融市场非平稳，三年前的规律今天未必有效。代价是样本更少、估计方差更大。两者常都试一下。"}
```

## 2. 仿写：比较扩展窗口和滚动窗口

```python mimic
import numpy as np
import pandas as pd
from sklearn.model_selection import TimeSeriesSplit

n = 100
# TODO 1：把 gap 改成 5，观察训练集末尾怎么变化
# TODO 2：加上 max_train_size=30，变成滚动窗口，观察训练集起点怎么变化
tscv = TimeSeriesSplit(n_splits=4, test_size=10, gap=0)

for k, (tr, te) in enumerate(tscv.split(np.arange(n))):
    print(f"fold {k + 1}: 训练 [{tr[0]:>2} ~ {tr[-1]:>2}] 共 {len(tr):>2} 个 | 测试 [{te[0]} ~ {te[-1]}]")
```

## 3. 手写挑战

实现 `walk_forward_splits(n, n_splits, test_size, gap=0, max_train_size=None)`，返回由 `(train_idx, test_idx)` 组成的列表（numpy 整数数组），规则与 sklearn `TimeSeriesSplit` 一致：

- 测试集是最后 `n_splits × test_size` 个样本，按顺序切成 `n_splits` 段；
- 第 k 段测试集起点为 `test_start`，训练集为 `[0, test_start - gap)`；
- 如果给了 `max_train_size`，训练集只保留**最后** `max_train_size` 个。

```python challenge
import numpy as np

def walk_forward_splits(n, n_splits, test_size, gap=0, max_train_size=None):
    splits = []
    # 你的代码
    return splits
```

```python check
from sklearn.model_selection import TimeSeriesSplit
for _args in [(100, 4, 10, 0, None), (100, 4, 10, 5, None), (250, 5, 20, 20, 60), (57, 3, 7, 2, 15)]:
    _n, _k, _ts, _gap, _mx = _args
    _mine = walk_forward_splits(_n, _k, _ts, gap=_gap, max_train_size=_mx)
    _ref = list(TimeSeriesSplit(n_splits=_k, test_size=_ts, gap=_gap, max_train_size=_mx).split(np.arange(_n)))
    assert isinstance(_mine, list) and len(_mine) == _k, f"{_args}: 应返回 {_k} 个 fold"
    for (_a, _b), (_ra, _rb) in zip(_mine, _ref):
        assert np.array_equal(np.asarray(_a), _ra), f"{_args}: 训练集索引不一致，期望 {_ra[0]}~{_ra[-1]}，你的是 {_a[0]}~{_a[-1]}"
        assert np.array_equal(np.asarray(_b), _rb), f"{_args}: 测试集索引不一致"
        assert max(_a) < min(_b) - _gap, "训练集必须在测试集之前并留出 gap"
print("✅ 全部检查通过：和 sklearn TimeSeriesSplit 完全一致")
```

```python solution
import numpy as np

def walk_forward_splits(n, n_splits, test_size, gap=0, max_train_size=None):
    splits = []
    first_test = n - n_splits * test_size
    for k in range(n_splits):
        test_start = first_test + k * test_size
        test_idx = np.arange(test_start, test_start + test_size)
        train_end = test_start - gap
        train_start = 0 if max_train_size is None else max(0, train_end - max_train_size)
        splits.append((np.arange(train_start, train_end), test_idx))
    return splits

for tr, te in walk_forward_splits(50, 3, 5, gap=2, max_train_size=20):
    print("train", tr[0], "~", tr[-1], "| test", te[0], "~", te[-1])
```

## 面试高频问答

- **Q：金融时序模型怎么做交叉验证？** —— 时序 walk-forward 切分，训练在前、测试在后；训练和测试之间留 gap ≥ 标签周期；面板数据按日期切；最后再留一段完全不碰的**样本外（OOT）**做最终评估。
- **Q：什么是 Purged K-Fold？** —— 《Advances in Financial Machine Learning》提出的方法：允许测试集在中间，但把与测试期标签窗口重叠的训练样本“清洗（purge）”掉，并在测试期后再加 embargo。是 gap 思想的推广。
- **Q：调参用哪段数据？** —— 只能用训练 + 验证段（时序 CV 内部）。测试 / OOT 段只在最后看一次；反复看测试集调参 = 用测试集训练。

> ✅ **下一步**：切分对了，用什么指标评价？风控看 AUC / KS，量化因子看 IC——下一节全部手写。
