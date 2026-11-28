> 🎯 **本节目标**：从仓位算到净值曲线：策略收益、**换手率**、**交易成本**、复利净值；以及多资产组合收益。最后手写一个 20 行的向量化回测函数。

## 1. 理解：向量化回测的 4 行核心

```python
ret       = close.pct_change().fillna(0)          # 标的每日收益
turnover  = position.diff().abs()                 # 每天调仓的幅度（第一天 = |首日仓位|）
strat_ret = position * ret - cost * turnover      # 扣成本后的策略收益
nav       = (1 + strat_ret).cumprod()             # 复利净值，从 1 开始
```

- **交易成本**按**成交金额**收：仓位从 0 → 1 换手 1，从 1 → -1 换手 2。`cost=0.001` 表示单边千分之一（佣金 + 冲击成本的粗略估计；A 股卖出还有印花税）。
- **净值用连乘**而不是累加：`(1+r).cumprod()`。累加 `r.cumsum()` 只在收益很小时近似成立。
- **多资产组合**：当日组合收益 = Σ 权重 × 各资产**简单**收益（还记得前置单元的表格吗）。

**向量化 vs 事件驱动**：向量化回测（本节）用 Pandas 整列计算，快、代码少，适合研究阶段；事件驱动回测（逐根 K 线循环、模拟撮合）更真实，适合处理复杂订单、资金约束——属于后续扩容内容。

```python demo
import numpy as np
import pandas as pd

rng = np.random.default_rng(31)
n = 500
dates = pd.bdate_range("2022-01-03", periods=n)
drift = np.repeat(rng.choice([-0.001, 0.0012], size=n // 50), 50)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(drift, 0.013))), index=dates)
ret = close.pct_change().fillna(0)

def ma_pos(c, fast, slow):
    return (c.rolling(fast).mean() > c.rolling(slow).mean()).astype(float).shift(1).fillna(0)

def run(position, cost):
    turnover = position.diff().abs()
    turnover.iloc[0] = abs(position.iloc[0])
    strat = position * ret - cost * turnover
    return strat, turnover

rows = {}
for name, (f, s) in {"慢速 (20,60)": (20, 60), "快速 (2,5)": (2, 5)}.items():
    pos = ma_pos(close, f, s)
    for cost in [0, 0.001, 0.003]:
        strat, to = run(pos, cost)
        nav = (1 + strat).cumprod()
        rows[(name, cost)] = {"年化换手(倍)": to.sum() / n * 252, "总收益": nav.iloc[-1] - 1,
                              "夏普": strat.mean() / strat.std() * np.sqrt(252)}
show(pd.DataFrame(rows).T.rename_axis(["策略", "单边成本"]))
print("结论：高换手策略对成本极其敏感，回测不加成本 = 自欺欺人")

# 复利 vs 简单累加
strat, _ = run(ma_pos(close, 20, 60), 0.001)
print(f"\n复利净值终值 {(1 + strat).cumprod().iloc[-1]:.4f}  vs  简单累加 {1 + strat.cumsum().iloc[-1]:.4f}")

# —— 多资产等权组合（每天再平衡到等权）——
R = pd.DataFrame(rng.normal(0.0004, [0.01, 0.015, 0.02], size=(n, 3)), index=dates, columns=["A", "B", "C"])
w = pd.Series([1 / 3] * 3, index=R.columns)
port = (R * w).sum(axis=1)
print(f"\n等权组合年化波动 {port.std() * np.sqrt(252):.2%}，单资产平均 {(R.std() * np.sqrt(252)).mean():.2%} ← 分散化降低波动")

import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 3))
for cost in [0, 0.001, 0.003]:
    s, _ = run(ma_pos(close, 2, 5), cost)
    ax.plot((1 + s).cumprod(), label=f"fast MA(2,5) cost={cost}")
ax.plot((1 + ret).cumprod(), color="gray", lw=0.8, label="buy & hold")
ax.legend(fontsize=8); ax.set_title("Same signal, different transaction costs")
plt.tight_layout()
```

```quiz
{"q": "仓位从 +1（满仓做多）直接变成 -1（满仓做空），这一天的换手是多少？", "options": ["0", "1", "2", "-2"], "answer": 2, "explain": "要先卖出 1 份平多，再卖出 1 份开空，成交金额是仓位的 2 倍，所以 |(-1) - 1| = 2。"}
```

```quiz
{"q": "策略每日收益序列 r，计算净值曲线的正确方式是？", "options": ["r.cumsum()", "(1 + r).cumprod()", "r.cumprod()", "np.exp(r).cumsum()"], "answer": 1, "explain": "简单收益要连乘复利。如果是对数收益，则用 np.exp(r.cumsum())。"}
```

```quiz
{"q": "同一个信号，单边成本从 0 提到千分之三，哪类策略受影响最大？", "options": ["持仓周期长、换手低的策略", "换手率高的短线策略", "影响一样", "只影响做空的策略"], "answer": 1, "explain": "成本 = 成本率 × 换手。年换手 100 倍 × 0.3% = 每年 30% 的成本。"}
```

## 2. 仿写：加入卖出印花税

A 股印花税只在**卖出**时收取（目前为成交金额的 0.05%）。仓位减少的部分才是卖出。

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(32)
close = pd.Series(10 * np.exp(np.cumsum(rng.normal(0.0003, 0.015, 400))), index=pd.bdate_range("2022-01-03", periods=400))
ret = close.pct_change().fillna(0)
position = (close.rolling(5).mean() > close.rolling(20).mean()).astype(float).shift(1).fillna(0)

commission = 0.0003      # 佣金：买卖双边都收
stamp_tax = 0.0005       # 印花税：只在卖出时收

change = position.diff().fillna(position.iloc[0])
buy = change.clip(lower=0)            # 仓位增加 = 买入
sell = (-change).clip(lower=0)        # 仓位减少 = 卖出

# TODO：把成本改成 commission × (buy + sell) + stamp_tax × sell
cost = commission * (buy + sell)

strat = position * ret - cost
print(f"总成本占用 {cost.sum():.2%}，策略总收益 {(1 + strat).prod() - 1:.2%}")
```

## 3. 手写挑战

实现 `backtest(close, position, cost=0.001)`，返回 DataFrame，列为（按顺序）：

- `ret`：`close.pct_change()`，第一天填 0
- `position`：传入的仓位（假设已经 shift 过）
- `turnover`：`|position_t − position_{t−1}|`，第一天为 `|position_0|`
- `strat_ret`：`position × ret − cost × turnover`
- `nav`：`(1 + strat_ret)` 的累乘

```python challenge
import numpy as np
import pandas as pd

def backtest(close, position, cost=0.001):
    pass
```

```python check
_d = pd.bdate_range("2023-01-02", periods=6)
_c = pd.Series([10, 11, 12.1, 11.495, 11.495, 12.6445], index=_d)
_p = pd.Series([1, 1, 1, 0, -1, -1], index=_d, dtype=float)
_bt = backtest(_c, _p, cost=0.01)
assert isinstance(_bt, pd.DataFrame), "应返回 DataFrame"
assert list(_bt.columns) == ["ret", "position", "turnover", "strat_ret", "nav"], f"列名/顺序不对：{list(_bt.columns)}"
assert np.allclose(_bt["ret"], [0, 0.1, 0.1, -0.05, 0, 0.1]), "ret 计算不对（第一天应为 0）"
assert np.allclose(_bt["turnover"], [1, 0, 0, 1, 1, 0]), "turnover 不对：第一天 = |首日仓位|，之后 = |仓位变化|"
assert np.allclose(_bt["strat_ret"], [-0.01, 0.1, 0.1, -0.01, -0.01, -0.1]), "strat_ret = position*ret - cost*turnover"
assert np.isclose(_bt["nav"].iloc[-1], np.prod(1 + np.array([-0.01, 0.1, 0.1, -0.01, -0.01, -0.1]))), "nav 应为 (1+strat_ret) 的累乘"
assert np.isclose(backtest(_c, _p, cost=0)["nav"].iloc[2], 1.21), "无成本时前三天净值应为 1.21"
print("✅ 全部检查通过")
```

```python solution
import numpy as np
import pandas as pd

def backtest(close, position, cost=0.001):
    ret = close.pct_change().fillna(0)
    turnover = position.diff().abs()
    turnover.iloc[0] = abs(position.iloc[0])
    strat_ret = position * ret - cost * turnover
    nav = (1 + strat_ret).cumprod()
    return pd.DataFrame({"ret": ret, "position": position, "turnover": turnover, "strat_ret": strat_ret, "nav": nav})

_c = pd.Series([10, 10.5, 10.2, 10.8], index=pd.bdate_range("2023-01-02", periods=4))
print(backtest(_c, pd.Series([0, 1, 1, 0.0], index=_c.index)))
```

## 面试高频问答

- **Q：交易成本包括哪些？** —— 显性：佣金、印花税、过户费；隐性：买卖价差、**冲击成本**（大单推动价格）、滑点。小资金研究常用单边 0.1%~0.3% 粗估，资金大了要建冲击成本模型。
- **Q：换手率怎么定义？** —— 一般是“成交金额 / 组合市值”，按年化统计。日频选股策略年化换手 20~50 倍很常见。
- **Q：向量化回测有什么局限？** —— 难以处理资金约束、部分成交、涨跌停、复杂订单；路径依赖逻辑（止损、加仓）写起来别扭。这时用事件驱动框架（如 backtrader 等）。

> ✅ **下一步**：净值曲线有了，怎么用几个数字评价它？手写年化、夏普、最大回撤。
