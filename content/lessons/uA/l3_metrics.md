> 🎯 **本节目标**：不调包手写三个最常被问到的指标——风控的 **AUC、KS**，量化因子的 **IC / RankIC**，并理解为什么违约预测里“准确率 98%”可能一文不值。

## 1. 理解：不同场景看不同指标

**① 为什么不用准确率？** 违约率 2% 的样本里，模型永远预测“不违约”，准确率就有 98%，但一个坏人都没抓到。不平衡问题要看**排序能力**。

**② AUC（风控、通用二分类）**
随机抽一个正样本（违约）和一个负样本（正常），模型给正样本打分更高的概率。
- 0.5 = 瞎猜，1 = 完美。风控里 0.7~0.8 已经不错；量化涨跌预测 0.52~0.55 就可能有价值（信噪比极低）。
- **秩公式**（面试手写版）：把所有分数从小到大排名（并列取平均名次），
  `AUC = (正样本名次之和 − P(P+1)/2) / (P × N)`，P、N 是正负样本数。

**③ KS（风控特色指标）**
把阈值从高到低扫一遍，每个阈值下：`TPR` = 已抓到的坏人占全部坏人比例，`FPR` = 误伤的好人占全部好人比例。
`KS = max(TPR − FPR)`。经验上 KS > 0.3 可用，> 0.4 较好；太高（> 0.75）要怀疑数据泄露。

**④ IC / RankIC（量化因子）**
每一天，在所有股票之间计算**因子值与下期收益**的相关系数：Pearson 叫 IC，Spearman（先排名再算相关）叫 RankIC。得到一条 IC 时间序列：
- **IC 均值**：0.03~0.05 就算不错的因子（是的，就这么小）；
- **ICIR = IC 均值 / IC 标准差**：衡量稳定性，> 0.5 较好；
- RankIC 对异常值更稳健，更常用。

```python demo
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve

rng = np.random.default_rng(0)
n = 5000
y = (rng.uniform(size=n) < 0.02).astype(int)                 # 2% 违约率
score = rng.normal(0, 1, n) + 1.2 * y                          # 违约者分数整体偏高

# 准确率陷阱
print("全部预测为 0 的准确率：", round((y == 0).mean(), 4), "← 看起来很高，其实没用")

# 手写 AUC（秩公式）
ranks = pd.Series(score).rank()                                # 平均名次处理并列
P, N = y.sum(), len(y) - y.sum()
auc_manual = (ranks[y == 1].sum() - P * (P + 1) / 2) / (P * N)
print(f"手写 AUC = {auc_manual:.4f}   sklearn = {roc_auc_score(y, score):.4f}")

# 手写 KS：按分数从高到低累计
order = np.argsort(-score)
tpr = np.cumsum(y[order]) / P
fpr = np.cumsum(1 - y[order]) / N
ks_manual = np.max(tpr - fpr)
fpr_s, tpr_s, _ = roc_curve(y, score)
print(f"手写 KS  = {ks_manual:.4f}   sklearn roc_curve 推出 = {np.max(tpr_s - fpr_s):.4f}")

# —— 因子 IC：20 只股票 × 120 天 ——
dates = pd.bdate_range("2023-01-02", periods=120)
codes = [f"S{i:02d}" for i in range(20)]
factor = pd.DataFrame(rng.normal(0, 1, (120, 20)), index=dates, columns=codes)
fwd_ret = 0.0015 * factor + rng.normal(0, 0.03, (120, 20))     # 下期收益 = 微弱因子效应 + 大量噪声

ic = factor.corrwith(fwd_ret, axis=1)                          # 每天一个 Pearson IC
rank_ic = factor.rank(axis=1).corrwith(fwd_ret.rank(axis=1), axis=1)   # RankIC
print(f"\nIC 均值 = {ic.mean():.4f} | RankIC 均值 = {rank_ic.mean():.4f} | ICIR = {rank_ic.mean() / rank_ic.std():.3f}")
print(f"IC > 0 的天数占比 = {(rank_ic > 0).mean():.1%}")

import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 2.8))
ax.bar(rank_ic.index, rank_ic.values, width=1.5, color=np.where(rank_ic > 0, "#4c78a8", "#e45756"))
ax.plot(rank_ic.index, rank_ic.cumsum() / 10, color="black", label="cumulative RankIC / 10")
ax.axhline(0, color="gray", lw=0.8); ax.legend(); ax.set_title("Daily RankIC")
plt.tight_layout()
```

```quiz
{"q": "违约率 1% 的数据集，模型 A 准确率 99%，模型 B 准确率 95%。能说明 A 更好吗？", "options": ["能，准确率高就更好", "不能，A 可能只是把所有人都预测为正常；应比较 AUC / KS 等排序指标", "能，因为 99% 已经很高了", "不能，应该比较训练时间"], "answer": 1, "explain": "不平衡分类中，准确率被多数类主导。另外业务上还会看在某个通过率下的坏账率（下一节 lift 表）。"}
```

```quiz
{"q": "关于 AUC 的含义，哪个说法正确？", "options": ["预测正确的比例", "随机取一个正样本和一个负样本，正样本得分更高的概率", "正样本中被预测为正的比例", "KS 的平方"], "answer": 1, "explain": "这就是秩公式的来源：统计所有 (正, 负) 样本对中正样本排在前面的比例。"}
```

```quiz
{"q": "一个选股因子的日度 RankIC 均值为 0.04。这说明？", "options": ["因子几乎没用，相关系数太低了", "在量化里这是一个不错的因子，需要再看 ICIR 和分组收益确认稳定性", "说明数据有泄露", "说明应该换成 Pearson IC"], "answer": 1, "explain": "股票收益信噪比极低，0.03~0.05 的 RankIC 就有实用价值。反过来，RankIC 0.3 才要怀疑前视偏差。"}
```

## 2. 仿写：在信号强度不同时观察指标变化

```python mimic
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

rng = np.random.default_rng(1)
n = 3000
y = (rng.uniform(size=n) < 0.05).astype(int)

# TODO 1：把 strength 依次改成 0、0.5、1、2，记录 AUC 和 KS 的变化
strength = 1.0
score = rng.normal(0, 1, n) + strength * y

order = np.argsort(-score)
P, N = y.sum(), (1 - y).sum()
ks = np.max(np.cumsum(y[order]) / P - np.cumsum(1 - y[order]) / N)
print(f"strength={strength}: AUC={roc_auc_score(y, score):.3f}  KS={ks:.3f}")

# TODO 2：把 score 取负号（score = -score），AUC 会变成多少？说明什么？
```

## 3. 手写挑战

不用 sklearn，实现三个函数：

1. `auc_score(y, s)`：秩公式，**并列分数取平均名次**（`pd.Series.rank()` 默认就是）；
2. `ks_score(y, s)`：KS 值。注意**并列分数**要作为同一个阈值处理（提示：按分数分组求和后再累加）；
3. `rank_ic(factor, fwd_ret)`：输入两个同形状宽表（行=日期，列=股票），返回每天的 Spearman 相关（Series）。只用两者都非 NaN 的股票计算。

```python challenge
import numpy as np
import pandas as pd

def auc_score(y, s):
    pass

def ks_score(y, s):
    pass

def rank_ic(factor, fwd_ret):
    pass
```

```python check
from sklearn.metrics import roc_auc_score, roc_curve
_rng = np.random.default_rng(42)
_y = (_rng.uniform(size=2000) < 0.1).astype(int)
_s = np.round(_rng.normal(0, 1, 2000) + _y, 1)                    # 保留 1 位小数 → 大量并列分数
assert np.isclose(auc_score(_y, _s), roc_auc_score(_y, _s)), f"AUC 不对：{auc_score(_y, _s)} vs {roc_auc_score(_y, _s)}（并列处理？）"
assert np.isclose(auc_score(_y, -_s), 1 - roc_auc_score(_y, _s)), "分数取反后 AUC 应为 1-AUC"
_f, _t, _ = roc_curve(_y, _s)
assert np.isclose(ks_score(_y, _s), np.max(_t - _f)), f"KS 不对：{ks_score(_y, _s)} vs {np.max(_t - _f)}（并列分数要合并为一个阈值）"
_d = pd.bdate_range("2023-01-02", periods=30)
_fa = pd.DataFrame(_rng.normal(size=(30, 8)), index=_d, columns=list("ABCDEFGH"))
_fr = 0.5 * _fa + pd.DataFrame(_rng.normal(size=(30, 8)), index=_d, columns=_fa.columns)
_fa.iloc[0] = np.nan                                             # 整行缺失
_fa.iloc[5, 2] = np.nan; _fr.iloc[7, 4] = np.nan                 # 零星缺失
_ic = rank_ic(_fa, _fr)
assert isinstance(_ic, pd.Series) and len(_ic) == 30, "应返回长度 30 的 Series（每天一个值）"
for _i in [3, 5, 7, 20]:
    _m = _fa.iloc[_i].notna() & _fr.iloc[_i].notna()
    _ref = _fa.iloc[_i][_m].corr(_fr.iloc[_i][_m], method="spearman")
    assert np.isclose(_ic.iloc[_i], _ref), f"第 {_i} 天 RankIC 不对：{_ic.iloc[_i]} vs {_ref}（只用两边都非 NaN 的股票）"
assert np.isnan(_ic.iloc[0]), "整行缺失的日期应为 NaN"
print("✅ 全部检查通过")
```

```python solution
import numpy as np
import pandas as pd

def auc_score(y, s):
    y = np.asarray(y)
    ranks = pd.Series(s).rank().to_numpy()          # 并列取平均名次
    P = y.sum(); N = len(y) - P
    return (ranks[y == 1].sum() - P * (P + 1) / 2) / (P * N)

def ks_score(y, s):
    df = pd.DataFrame({"y": np.asarray(y), "s": np.asarray(s)})
    g = df.groupby("s")["y"].agg(["sum", "count"]).sort_index(ascending=False)  # 同分数 = 同一阈值
    P = df["y"].sum(); N = len(df) - P
    tpr = g["sum"].cumsum() / P
    fpr = (g["count"] - g["sum"]).cumsum() / N
    return float((tpr - fpr).max())

def rank_ic(factor, fwd_ret):
    mask = factor.notna() & fwd_ret.notna()
    f = factor.where(mask).rank(axis=1)
    r = fwd_ret.where(mask).rank(axis=1)
    return f.corrwith(r, axis=1)

print(auc_score([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]), ks_score([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]))
```

## 面试高频问答

- **Q：AUC 和 KS 的关系？** —— 都基于 ROC 曲线：AUC 是曲线下面积（整体排序能力），KS 是曲线与对角线的最大垂直距离（最佳区分点的能力）。风控报告里两个都要给。
- **Q：IC 为什么要用 Spearman？** —— 收益分布厚尾，少数极端值会主导 Pearson 相关；排名后更稳健，也更符合“按因子排序选股”的使用方式。
- **Q：除了 IC 还怎么评价因子？** —— **分组回测**：每天按因子分 5 组，看各组未来收益是否单调、多空组合（第 5 组 − 第 1 组）收益与夏普；还有换手率、因子衰减（IC 随预测周期的变化）。

> ✅ **下一步**：指标都会手写了，开始正式训练 LightGBM，并学会看特征重要性、识别过拟合。
