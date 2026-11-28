> 🎯 **本节目标**：搞清楚回测里最核心的一行代码 `position = signal.shift(1)`；会把均线信号变成仓位；会做**波动率目标（volatility targeting）**仓位管理。

## 1. 理解：信号、仓位、收益的时间线

一个日频策略的时间线（**这张图面试时要能画出来**）：

```
t 日收盘  ── 拿到 t 日收盘价 → 计算 t 日信号 signal_t
t+1 日    ── 按信号建仓，持有一整天 → 赚 t+1 日的收益 ret_{t+1}
```

所以 **t+1 日的持仓 = t 日的信号**：`position = signal.shift(1)`，策略收益 `strat_ret = position × ret`。
（近似：用 t 日收盘价成交其实也做不到，更严格的做法是 t+1 日开盘价成交，首版先用收盘价近似。）

**信号 → 仓位的几种映射**

| 类型 | 仓位取值 | 说明 |
|---|---|---|
| 只做多 | {0, 1} | A 股个股常见（融券受限） |
| 多空 | {-1, 0, 1} | 期货、海外市场 |
| 连续仓位 | 实数 | 例如按预测概率或波动率调整 |

**波动率目标**：`仓位 = 目标波动率 / 近期实际波动率`，市场剧烈波动时自动降仓，平静时加仓，让策略风险更稳定。注意：实际波动率要用**过去**的数据估计，同样要 `shift(1)`，还要设上限（杠杆限制）。

```python demo
import numpy as np
import pandas as pd

# 模拟带“趋势段”的价格：漂移项按阶段切换，均线策略才有用武之地
rng = np.random.default_rng(21)
n = 750
drift = np.repeat(rng.choice([-0.0015, 0.0005, 0.0015], size=n // 75), 75)
vol = np.repeat(rng.choice([0.008, 0.015, 0.03], size=n // 75), 75)
dates = pd.bdate_range("2021-01-04", periods=n)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(drift, vol))), index=dates)
ret = close.pct_change().fillna(0)

fast, slow = 10, 40
ma_f, ma_s = close.rolling(fast).mean(), close.rolling(slow).mean()
signal = (ma_f > ma_s).astype(float)                 # t 日收盘后算出：1=看多，0=空仓

position = signal.shift(1).fillna(0)                 # ✅ t+1 日才持仓
strat = position * ret
leak = signal * ret                                  # ❌ 当天信号吃当天收益

def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252)

print(f"买入持有 夏普 = {sharpe(ret):.2f}")
print(f"均线策略 夏普 = {sharpe(strat):.2f}（正确）   vs   {sharpe(leak):.2f}（漏了 shift，虚高）")
print(f"平均持仓 = {position.mean():.2f} | 换仓次数 = {int(position.diff().abs().sum())}")

# —— 多空版本：信号 ∈ {-1, +1} ——
ls_pos = np.sign(ma_f - ma_s).shift(1).fillna(0)
print(f"多空版本 夏普 = {sharpe(ls_pos * ret):.2f}")

# —— 波动率目标：目标年化 15%，杠杆上限 2 倍 ——
realized = ret.rolling(20).std() * np.sqrt(252)
vt_weight = (0.15 / realized).clip(upper=2.0).shift(1).fillna(0)
vt_strat = position * vt_weight * ret
print(f"均线 + 波动率目标 夏普 = {sharpe(vt_strat):.2f}")
print(f"滚动年化波动的波动（越小越稳）：原策略 {(strat.rolling(60).std() * np.sqrt(252)).std():.3f}"
      f" → 波动率目标后 {(vt_strat.rolling(60).std() * np.sqrt(252)).std():.3f}")

import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 1, figsize=(8, 4.5), sharex=True)
axes[0].plot(close, lw=1, label="close"); axes[0].plot(ma_f, lw=0.8, label=f"MA{fast}"); axes[0].plot(ma_s, lw=0.8, label=f"MA{slow}")
axes[0].legend(fontsize=8)
axes[1].plot((1 + ret).cumprod(), label="buy & hold"); axes[1].plot((1 + strat).cumprod(), label="MA cross")
axes[1].plot((1 + vt_strat).cumprod(), label="MA cross + vol target"); axes[1].legend(fontsize=8)
plt.tight_layout()
```

```quiz
{"q": "持仓 = 信号.shift(1)。这段代码会打印什么？", "code": "import pandas as pd\nsignal = pd.Series([0, 1, 1, 0])\nprint(signal.shift(1).fillna(0).tolist())", "options": ["[0, 1, 1, 0]", "[0.0, 0.0, 1.0, 1.0]", "[1.0, 1.0, 0.0, 0.0]", "[0.0, 1.0, 1.0, 0.0]"], "answer": 1, "explain": "整体往后挪一天：第 t 天的仓位等于第 t−1 天的信号；第一天没有前一天，填 0。"}
```

```quiz
{"q": "为什么 `strat_ret = signal * ret` 是错的？", "options": ["因为 signal 有 NaN", "signal_t 用了 t 日收盘价，而 ret_t 是 t 日全天的收益——相当于收盘后回到开盘去下单", "因为应该相加而不是相乘", "没有错"], "answer": 1, "explain": "正确写法是 `signal.shift(1) * ret`。这是量化面试最最常考的一个点。"}
```

```quiz
{"q": "波动率目标仓位 `target_vol / realized_vol` 中，realized_vol 也需要 shift(1) 吗？", "options": ["不需要，波动率不是信号", "需要，t 日的 realized_vol 包含 t 日收益，只能用于 t+1 日的仓位", "只有多空策略才需要", "只在高频时需要"], "answer": 1, "explain": "**凡是决定仓位的量**都要满足“决策时已知”。另外要设杠杆上限，防止极低波动时仓位爆炸。"}
```

## 2. 仿写：改成多空 + 换参数

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(22)
n = 600
drift = np.repeat(rng.choice([-0.001, 0.001], size=n // 100), 100)
close = pd.Series(50 * np.exp(np.cumsum(rng.normal(drift, 0.012))), index=pd.bdate_range("2022-01-03", periods=n))
ret = close.pct_change().fillna(0)

# TODO 1：把均线参数改成 (20, 60)
fast, slow = 5, 20
signal = (close.rolling(fast).mean() > close.rolling(slow).mean()).astype(float)

# TODO 2：改成多空信号：看多 +1，看空 -1（提示：signal * 2 - 1，或 np.sign(ma_f - ma_s)）
position = signal.shift(1).fillna(0)

strat = position * ret
print(f"fast={fast}, slow={slow}: 年化收益 {strat.mean() * 252:.2%}，夏普 {strat.mean() / strat.std() * np.sqrt(252):.2f}")
print("仓位取值:", sorted(position.unique().tolist()))
```

## 3. 手写挑战

1. `ma_cross_position(close, fast, slow)`：快均线 > 慢均线时信号为 1，否则 0；返回**已经 shift(1)** 的仓位，NaN 填 0，dtype 为 float。
2. `vol_target_weight(ret, target=0.10, window=20, cap=2.0)`：`target / (ret 的 window 日滚动标准差 × √252)`，上限 `cap`，然后 shift(1)，NaN 填 0。

```python challenge
import numpy as np
import pandas as pd

def ma_cross_position(close, fast, slow):
    pass

def vol_target_weight(ret, target=0.10, window=20, cap=2.0):
    pass
```

```python check
_rng = np.random.default_rng(4)
_c = pd.Series(20 * np.exp(np.cumsum(_rng.normal(0, 0.015, 300))), index=pd.bdate_range("2022-01-03", periods=300))
_p = ma_cross_position(_c, 5, 30)
assert isinstance(_p, pd.Series) and len(_p) == 300, "应返回与 close 等长的 Series"
assert _p.dtype.kind == "f" and set(_p.unique()) <= {0.0, 1.0}, "仓位应为 0.0 / 1.0 的 float"
_raw = (_c.rolling(5).mean() > _c.rolling(30).mean()).astype(float)
assert _p.iloc[0] == 0, "第一天没有前一天信号，仓位应为 0"
assert np.array_equal(_p.iloc[1:].values, _raw.iloc[:-1].values), "仓位应等于前一天的信号（shift(1)）"
_r = _c.pct_change()
_w = vol_target_weight(_r, target=0.1, window=20, cap=2.0)
_rv = _r.rolling(20).std() * np.sqrt(252)
assert np.isclose(_w.iloc[100], min(0.1 / _rv.iloc[99], 2.0)), "权重应为 target / 前一天的年化波动（再截断到 cap）"
assert _w.max() <= 2.0 + 1e-12 and _w.notna().all(), "权重不应超过 cap，且不应有 NaN"
_calm = pd.Series(np.r_[np.zeros(1), np.full(99, 0.0001)], index=_c.index[:100])
_wc = vol_target_weight(_calm + _rng.normal(0, 1e-6, 100), target=0.1, window=20, cap=2.0)
assert np.isclose(_wc.iloc[-1], 2.0), "极低波动时应被 cap 限制在 2.0"
print("✅ 全部检查通过")
```

```python solution
import numpy as np
import pandas as pd

def ma_cross_position(close, fast, slow):
    signal = (close.rolling(fast).mean() > close.rolling(slow).mean()).astype(float)
    return signal.shift(1).fillna(0.0)

def vol_target_weight(ret, target=0.10, window=20, cap=2.0):
    realized = ret.rolling(window).std() * np.sqrt(252)
    return (target / realized).clip(upper=cap).shift(1).fillna(0.0)

_c = pd.Series(np.r_[np.linspace(10, 12, 40), np.linspace(12, 9, 40)], index=pd.bdate_range("2023-01-02", periods=80))
print(ma_cross_position(_c, 5, 20).iloc[[25, 45, 79]])
```

## 面试高频问答

- **Q：回测中如何避免前视偏差？** —— 信号统一 shift(1)；成交价用下一根 K 线的开盘价或 VWAP；所有参数（波动率、均值）滚动估计；特征按公告日对齐。
- **Q：A 股回测还要注意什么？** —— T+1（当天买入不能当天卖出）、涨跌停无法成交、停牌、只能做多个股；手续费 + 印花税（卖出单边）。
- **Q：为什么要做波动率目标？** —— 收益波动聚集（大波动后常跟大波动），按波动率缩放仓位能让风险更平稳、往往提升夏普；也是 CTA / 风险平价的基础思想。

> ✅ **下一步**：有了仓位，算净值——别忘了交易成本，它能吃掉一个高换手策略的全部利润。
