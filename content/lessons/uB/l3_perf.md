> 🎯 **本节目标**：手写一份绩效报表——年化收益、年化波动、夏普比率、**最大回撤**、卡玛比率、胜率，并理解每个指标的局限。最大回撤是量化面试 coding 题的常客。

## 1. 理解：公式与陷阱

设日收益序列 `r`，共 `n` 天，一年按 252 个交易日：

| 指标 | 公式 | 说明 |
|---|---|---|
| 累计收益 | `∏(1+r) − 1` | |
| **年化收益** | `(∏(1+r))^(252/n) − 1` | 几何年化。`mean×252` 是算术近似，会高估 |
| 年化波动 | `std(r) × √252` | |
| **夏普比率** | `mean(r) / std(r) × √252` | 假设无风险利率为 0；严格应先减去无风险收益 |
| **最大回撤** | `min(nav / nav.cummax() − 1)` | 从历史最高点跌下来的最大幅度，负数 |
| 卡玛比率 | `年化收益 / |最大回撤|` | 每承受 1 单位回撤换来多少收益 |
| 胜率 | `(r > 0)` 的天数占比 | 胜率低也可以赚钱（盈亏比高） |

**最大回撤的一行核心**：`drawdown = nav / nav.cummax() - 1`，`cummax()` 是“截至今天的历史最高净值”。
⚠️ 要算上**起点净值 1**：如果第一天就亏损，最高点是期初的 1，而不是第一天的净值。

**夏普的局限**：假设收益近似正态，对“平时小赚、偶尔爆亏”（卖期权类）的策略会严重高估；样本太短时估计误差很大（2 年数据的夏普标准误约 0.7）。

```python demo
import numpy as np
import pandas as pd

rng = np.random.default_rng(41)
dates = pd.bdate_range("2021-01-04", periods=756)                       # 约 3 年
r = pd.Series(rng.normal(0.0005, 0.012, len(dates)), index=dates)
r.iloc[300:340] -= 0.006                                                  # 人为制造一段回撤

nav = (1 + r).cumprod()
n = len(r)
total = nav.iloc[-1] - 1
ann_ret = nav.iloc[-1] ** (252 / n) - 1
ann_vol = r.std() * np.sqrt(252)
sharpe = r.mean() / r.std() * np.sqrt(252)

nav0 = pd.concat([pd.Series([1.0], index=[dates[0] - pd.offsets.BDay(1)]), nav])   # 补上起点 1
dd = nav0 / nav0.cummax() - 1
mdd = dd.min()
trough = dd.idxmin()
peak = nav0.loc[:trough].idxmax()
recover = nav0.loc[trough:][nav0.loc[trough:] >= nav0.loc[peak]].index
print(f"累计收益 {total:.2%} | 年化收益 {ann_ret:.2%}（算术近似 {r.mean() * 252:.2%}）")
print(f"年化波动 {ann_vol:.2%} | 夏普 {sharpe:.2f} | 胜率 {(r > 0).mean():.1%}")
print(f"最大回撤 {mdd:.2%}：从 {peak.date()} 的高点跌到 {trough.date()}，"
      + (f"{recover[0].date()} 才回到新高" if len(recover) else "至今未回到新高"))
print(f"卡玛比率 {ann_ret / abs(mdd):.2f}")

# 按年度统计——面试时常被要求“把绩效按年拆开”
yearly = pd.DataFrame({
    "收益": r.groupby(r.index.year).apply(lambda x: (1 + x).prod() - 1),
    "夏普": r.groupby(r.index.year).apply(lambda x: x.mean() / x.std() * np.sqrt(252)),
})
show(yearly)

import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 1, figsize=(8, 4), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
axes[0].plot(nav0, lw=1); axes[0].plot(nav0.cummax(), lw=0.8, ls="--", color="gray"); axes[0].set_title("NAV and running peak")
axes[0].axvspan(peak, trough, color="red", alpha=0.15)
axes[1].fill_between(dd.index, dd.values, 0, color="#e45756"); axes[1].set_title("Drawdown")
plt.tight_layout()
```

```quiz
{"q": "策略日收益均值 0.04%，日标准差 1%，（无风险利率按 0）年化夏普约为？", "options": ["0.04", "0.63", "10.1", "0.25"], "answer": 1, "explain": "0.0004 / 0.01 × √252 ≈ 0.04 × 15.87 ≈ 0.63。面试常要求心算，记住 √252 ≈ 15.9。"}
```

```quiz
{"q": "净值序列 1.0 → 1.2 → 0.9 → 1.1 → 0.95，最大回撤是？", "options": ["-25%", "-20.8%", "-13.6%", "-5%"], "answer": 0, "explain": "最高点 1.2，之后最低 0.9：0.9/1.2 − 1 = −25%。后面 1.1 → 0.95 只是 −13.6%，不是最大。"}
```

```quiz
{"q": "两个策略夏普都是 1.5。A 最大回撤 -8%，B 最大回撤 -35%。说明什么？", "options": ["两者完全等价", "B 的收益分布可能有更厚的左尾或波动聚集，夏普没能反映尾部风险", "A 的年化收益一定更高", "B 的数据一定有错"], "answer": 1, "explain": "夏普只用均值和标准差，看不到尾部和路径。所以绩效报表一定同时给出夏普 + 最大回撤（以及卡玛）。"}
```

## 2. 仿写：加入无风险利率与索提诺比率

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
r = pd.Series(rng.normal(0.0004, 0.01, 504), index=pd.bdate_range("2022-01-03", periods=504))

rf_annual = 0.02                       # 年化无风险利率 2%
rf_daily = rf_annual / 252

# TODO 1：夏普改为用超额收益计算：excess = r - rf_daily，sharpe = excess.mean() / excess.std() * √252
sharpe = r.mean() / r.std() * np.sqrt(252)

# TODO 2：索提诺比率：分母只用“下行波动” downside = r[r < 0].std() * √252，
#         sortino = (r.mean() * 252) / downside
sortino = None

print(f"夏普 = {sharpe:.3f}，索提诺 = {sortino}")
```

## 3. 手写挑战

实现 `perf_report(r, periods=252)`，输入日收益 Series，返回 dict，键与定义：

- `total_return`：`∏(1+r) − 1`
- `ann_return`：`(∏(1+r))^(periods/n) − 1`
- `ann_vol`：`std × √periods`（Pandas 默认 ddof=1）
- `sharpe`：`mean / std × √periods`
- `max_drawdown`：负数；**净值要包含起点 1**
- `calmar`：`ann_return / |max_drawdown|`
- `win_rate`：`r > 0` 的占比

```python challenge
import numpy as np
import pandas as pd

def perf_report(r, periods=252):
    pass
```

```python check
_r = pd.Series([0.1, -0.2, 0.05, 0.1, -0.05, 0.02])
_rep = perf_report(_r)
assert isinstance(_rep, dict), "应返回 dict"
for _k in ["total_return", "ann_return", "ann_vol", "sharpe", "max_drawdown", "calmar", "win_rate"]:
    assert _k in _rep, f"缺少键 {_k}"
_nav = (1 + _r).cumprod()
assert np.isclose(_rep["total_return"], _nav.iloc[-1] - 1), "total_return 不对"
assert np.isclose(_rep["ann_return"], _nav.iloc[-1] ** (252 / 6) - 1), "ann_return 应为几何年化"
assert np.isclose(_rep["sharpe"], _r.mean() / _r.std() * np.sqrt(252)), "sharpe 不对"
assert np.isclose(_rep["max_drawdown"], 0.88 / 1.1 - 1), f"max_drawdown 应为 -20%，你的是 {_rep['max_drawdown']}"
assert np.isclose(_rep["win_rate"], 4 / 6), "win_rate 不对"
assert np.isclose(_rep["calmar"], _rep["ann_return"] / 0.2), "calmar 不对"
_rep2 = perf_report(pd.Series([-0.1, 0.05, 0.02]))
assert np.isclose(_rep2["max_drawdown"], -0.1), "第一天就亏 10% 时最大回撤应为 -10%（净值要包含起点 1）"
assert np.isclose(perf_report(pd.Series([0.01] * 12), periods=12)["ann_return"], 1.01 ** 12 - 1), "periods 参数没有生效"
print("✅ 全部检查通过")
```

```python solution
import numpy as np
import pandas as pd

def perf_report(r, periods=252):
    r = pd.Series(r).astype(float)
    n = len(r)
    nav = (1 + r).cumprod()
    nav0 = pd.concat([pd.Series([1.0]), nav], ignore_index=True)   # 包含起点 1
    mdd = (nav0 / nav0.cummax() - 1).min()
    ann_ret = nav.iloc[-1] ** (periods / n) - 1
    return {
        "total_return": nav.iloc[-1] - 1,
        "ann_return": ann_ret,
        "ann_vol": r.std() * np.sqrt(periods),
        "sharpe": r.mean() / r.std() * np.sqrt(periods),
        "max_drawdown": mdd,
        "calmar": ann_ret / abs(mdd) if mdd < 0 else np.inf,
        "win_rate": (r > 0).mean(),
    }

print({k: round(v, 4) for k, v in perf_report(pd.Series([0.01, -0.02, 0.015, 0.005])).items()})
```

## 面试高频问答

- **Q：手写最大回撤（常见 coding 题）。** —— 一次遍历：维护历史最高 `peak`，每步 `dd = x / peak - 1`，取最小值。O(n)。Pandas 一行：`(nav / nav.cummax() - 1).min()`。
- **Q：夏普比率的缺点？** —— 假设正态；对尾部风险不敏感；受估计误差影响大；可以通过降低波动“刷”出来（如平滑估值的私募产品）。补充指标：索提诺、卡玛、最大回撤、偏度峰度。
- **Q：信息比率和夏普的区别？** —— 信息比率 = 超额收益（相对基准）均值 / 跟踪误差，衡量相对基准的主动管理能力；夏普相对无风险利率。

> ✅ **下一步**：指标会算了，但回测结果到底可信吗？最后一节教你怎么“戳穿”一个过拟合的回测。
