> 🎯 **本节目标**：亲手“制造”一个过拟合的漂亮回测——在**纯随机游走**上扫参数、挑最好的，再看它在样本外原形毕露；理解**多重检验**为什么让“最好的回测”不可信；手写**滚动选参（walk-forward optimization）**。

## 1. 理解：你挑出来的“最佳参数”，可能只是运气最好的那个

假设你试了 200 个毫无预测能力的策略，每个的样本内夏普都是一个随机数。**其中最大的那个**，期望值会明显大于 0——不是因为它好，而是因为你挑了最大值。这就是**数据窥探（data snooping）/ 多重检验**问题。

识别过拟合的几个实用办法：

1. **样本内 / 样本外拆分**：参数只在样本内（IS）挑，在样本外（OOS）只看一次；
2. **参数稳定性**：好参数周围的参数也应该不错（参数“平原”），而不是孤立的“尖峰”；
3. **滚动选参**：每隔一段时间，只用**过去**的数据重新选参数，把所有样本外片段拼起来，才是这套“选参 + 交易”流程的真实表现；
4. **试了多少次要记录下来**：试的越多，对最佳结果的要求应越高（Deflated Sharpe Ratio 的思想）。

```python demo
import numpy as np
import pandas as pd

rng = np.random.default_rng(52)
n = 1008                                                   # 4 年
dates = pd.bdate_range("2020-01-02", periods=n)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.012, n))), index=dates)   # 零漂移随机游走：任何策略期望都赚不到钱

def strat_ret(c, fast, slow, cost=0.0005):
    pos = np.sign(c.rolling(fast).mean() - c.rolling(slow).mean()).shift(1).fillna(0)   # 多空均线
    return pos * c.pct_change().fillna(0) - cost * pos.diff().abs().fillna(0)

def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252)

IS, OOS = slice(0, 504), slice(504, None)                   # 前 2 年样本内，后 2 年样本外
fasts, slows = [2, 3, 5, 8, 10, 15, 20, 30], [10, 20, 30, 40, 60, 80, 100, 120]
rows = []
for f in fasts:
    for s in slows:
        if f < s:
            r = strat_ret(close, f, s)
            rows.append({"fast": f, "slow": s, "IS": sharpe(r.iloc[IS]), "OOS": sharpe(r.iloc[OOS])})
grid = pd.DataFrame(rows)
best = grid.loc[grid["IS"].idxmax()]
print(f"共测试 {len(grid)} 组参数")
print(f"样本内最佳: fast={best.fast:.0f}, slow={best.slow:.0f}，IS 夏普 {best.IS:.2f}  →  OOS 夏普 {best.OOS:.2f}")
print(f"所有参数 IS 夏普的中位数 {grid['IS'].median():.2f}；IS 与 OOS 夏普的相关系数 {grid['IS'].corr(grid['OOS']):.2f}")

# —— 更极端：200 个“抛硬币”策略 ——
R = close.pct_change().fillna(0).to_numpy()
coin = []
for k in range(200):
    pos = np.repeat(rng.choice([-1, 1], size=n // 5 + 1), 5)[:n]     # 每周随机决定多空
    sr = pd.Series(pos * R)
    coin.append((sharpe(sr[:504]), sharpe(sr[504:])))
coin = np.array(coin)
i = coin[:, 0].argmax()
print(f"\n200 个随机策略中样本内最好的：IS 夏普 {coin[i, 0]:.2f} → OOS 夏普 {coin[i, 1]:.2f}")
print(f"200 个随机策略 OOS 夏普的平均值 {coin[:, 1].mean():.2f}（本来就应该是 0 附近）")

import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
heat = grid.pivot(index="fast", columns="slow", values="IS")
im = axes[0].imshow(heat.values, cmap="RdYlGn", vmin=-1.5, vmax=1.5, aspect="auto")
axes[0].set_xticks(range(len(heat.columns)), heat.columns); axes[0].set_yticks(range(len(heat.index)), heat.index)
axes[0].set_xlabel("slow"); axes[0].set_ylabel("fast"); axes[0].set_title("In-sample Sharpe (random walk!)")
fig.colorbar(im, ax=axes[0])
axes[1].scatter(grid["IS"], grid["OOS"], s=14); axes[1].axhline(0, color="gray", lw=0.8); axes[1].axvline(0, color="gray", lw=0.8)
axes[1].set_xlabel("IS Sharpe"); axes[1].set_ylabel("OOS Sharpe"); axes[1].set_title("IS vs OOS")
plt.tight_layout()
```

```quiz
{"q": "在随机游走价格上测试 50 组均线参数，最佳参数样本内夏普 1.1。最合理的解读是？", "options": ["找到了有效策略", "这很可能是多重检验下的运气：从 50 个噪声里挑最大值，本来就会偏高", "应该再多测试 500 组参数找更好的", "说明随机游走可以预测"], "answer": 1, "explain": "试的次数越多，“最好结果”越不可信。所以要看样本外、看参数稳定性，并记录试过多少次。"}
```

```quiz
{"q": "关于“参数平原 vs 参数尖峰”，哪个说法正确？", "options": ["尖峰参数最好，因为夏普最高", "如果最佳参数周围的参数表现都很差（孤立尖峰），更可能是过拟合", "参数稳定性与过拟合无关", "应该选夏普最低的参数"], "answer": 1, "explain": "真实的规律通常对参数不敏感。热力图上一大片颜色都不错的区域，比一个孤立的亮点可信得多。"}
```

```quiz
{"q": "滚动选参（walk-forward optimization）最终评价的是什么？", "options": ["某一组固定参数的表现", "“只用过去数据选参，然后交易下一段”这一整套流程在样本外的表现", "样本内的最好表现", "所有参数表现的平均值"], "answer": 1, "explain": "它把“选参”本身也纳入了回测，避免了用全样本挑参数的前视偏差。"}
```

## 2. 仿写：看看“好参数”在不同时间段是否稳定

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(53)
n = 1260
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.012, n))), index=pd.bdate_range("2019-01-02", periods=n))

def strat_ret(c, fast, slow):
    pos = np.sign(c.rolling(fast).mean() - c.rolling(slow).mean()).shift(1).fillna(0)
    return pos * c.pct_change().fillna(0)

# TODO 1：把切分长度从 252（1 年）改成 126（半年），看每段的最佳参数是否更“乱跳”
seg_len = 252
# TODO 2：在 params 里多加几组参数，例如 (3, 15)、(15, 90)
params = [(5, 20), (10, 40), (20, 60), (30, 120)]

for start in range(0, n - seg_len + 1, seg_len):
    seg = slice(start, start + seg_len)
    s = {p: strat_ret(close, *p).iloc[seg] for p in params}
    sh = {p: r.mean() / r.std() * np.sqrt(252) for p, r in s.items()}
    best = max(sh, key=sh.get)
    print(f"{close.index[start].date()} 起：最佳参数 {best}，夏普 {sh[best]:.2f}")
```

## 3. 手写挑战

实现 `walk_forward_select(close, grid, train_len, test_len)`：

- 窗口从 `start = 0` 开始，每次前进 `test_len`：训练段 `[start, start+train_len)`，测试段 `[start+train_len, start+train_len+test_len)`（最后一段可以不足 `test_len`，直到数据结束）；
- 在训练段上，对 `grid` 中每组 `(fast, slow)` 计算夏普（用已给出的 `strategy_returns`），选夏普最高的；
- 用选中的参数，取测试段的策略收益；
- 返回 `(oos_returns, chosen)`：`oos_returns` 是所有测试段收益拼接的 Series；`chosen` 是列表，每个元素为 `(测试段第一天的日期, fast, slow)`。

> 💡 `strategy_returns` 只用过去数据（rolling + shift），所以在完整序列上计算一次再切片是安全的——这本身也可以用前置单元的截断测试验证。

```python challenge
import numpy as np
import pandas as pd

def strategy_returns(close, fast, slow):
    """已给出：多空均线策略日收益（无成本）。"""
    pos = np.sign(close.rolling(fast).mean() - close.rolling(slow).mean()).shift(1).fillna(0)
    return pos * close.pct_change().fillna(0)

def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else -np.inf

def walk_forward_select(close, grid, train_len, test_len):
    oos_parts, chosen = [], []
    # 你的代码
    return None, chosen
```

```python check
_rng = np.random.default_rng(77)
_n = 700
_c = pd.Series(100 * np.exp(np.cumsum(_rng.normal(0, 0.012, _n))), index=pd.bdate_range("2020-01-02", periods=_n))
_grid = [(5, 20), (10, 40), (20, 60)]
_oos, _ch = walk_forward_select(_c, _grid, train_len=250, test_len=100)
assert isinstance(_oos, pd.Series), "oos_returns 应为 Series"
assert len(_oos) == _n - 250 and _oos.index[0] == _c.index[250] and _oos.index[-1] == _c.index[-1], "样本外收益应覆盖第 250 天到最后一天"
assert _oos.index.is_unique, "样本外片段不应重叠"
assert len(_ch) == 5, f"应有 5 个窗口（450 天 / 每段 100 天，最后一段 50 天），实际 {len(_ch)}"
_sh0 = {p: sharpe(strategy_returns(_c, *p).iloc[0:250]) for p in _grid}
_best0 = max(_sh0, key=_sh0.get)
assert _ch[0][0] == _c.index[250] and tuple(_ch[0][1:]) == _best0, f"第一个窗口应选 {_best0}，你选了 {_ch[0]}"
assert np.allclose(_oos.iloc[:100], strategy_returns(_c, *_best0).iloc[250:350]), "第一段样本外收益应来自选中的参数"
_c2 = _c.copy(); _c2.iloc[450:] *= np.exp(np.cumsum(_rng.normal(0, 0.05, _n - 450)))   # 篡改第 450 天之后的价格
_oos2, _ = walk_forward_select(_c2, _grid, train_len=250, test_len=100)
assert np.allclose(_oos.iloc[:200], _oos2.iloc[:200]), "篡改未来价格不应改变之前的样本外收益——你的实现有前视！"
print("✅ 全部检查通过，各窗口选参：", [(str(d.date()), f, s) for d, f, s in _ch])
```

```python solution
import numpy as np
import pandas as pd

def strategy_returns(close, fast, slow):
    pos = np.sign(close.rolling(fast).mean() - close.rolling(slow).mean()).shift(1).fillna(0)
    return pos * close.pct_change().fillna(0)

def sharpe(r):
    return r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else -np.inf

def walk_forward_select(close, grid, train_len, test_len):
    oos_parts, chosen = [], []
    all_ret = {p: strategy_returns(close, *p) for p in grid}    # 因果计算，可一次算好
    start = 0
    while start + train_len < len(close):
        tr = slice(start, start + train_len)
        te = slice(start + train_len, start + train_len + test_len)
        scores = {p: sharpe(r.iloc[tr]) for p, r in all_ret.items()}
        best = max(scores, key=scores.get)
        part = all_ret[best].iloc[te]
        oos_parts.append(part)
        chosen.append((part.index[0], best[0], best[1]))
        start += test_len
    return pd.concat(oos_parts), chosen

_c = pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(0).normal(0, 0.01, 400))), index=pd.bdate_range("2021-01-04", periods=400))
_oos, _ch = walk_forward_select(_c, [(5, 20), (10, 40)], 200, 100)
print(len(_oos), _ch)
```

## 面试高频问答

- **Q：如何判断一个回测是否过拟合？** —— 样本外表现骤降；参数敏感（尖峰）；策略逻辑讲不出经济学直觉；交易次数太少；试过的组合很多。应对：留出 OOS、滚动选参、简化规则、多市场 / 多品种验证。
- **Q：什么是 Deflated Sharpe Ratio？** —— 根据尝试次数、收益分布的偏度峰度、样本长度，对观测到的最大夏普做“打折”，判断它是否显著高于“纯运气能达到的最大值”。
- **Q：回测和实盘差异的来源？** —— 成本与滑点低估、前视 / 幸存者偏差、过拟合、容量（资金大了冲击成本上升）、市场结构变化。

> 🎉 **单元 B 完成！** 你已经能手写完整的“信号 → 仓位 → 收益 → 绩效 → 样本外检验”流程。下一站：单元 C，金融大模型的 RAG 原型。
