> 🎯 **本节目标**：会定义函数（参数、默认值、`return`），分清 `return` 和 `print`；把前 5 节的知识串成**一个完整的小脚本**：读入价格 → 算收益 → 统计 → 打印报告。这就是本单元的产出。

## 1. 理解：函数 = 有名字的、可重复使用的代码

```python
def 函数名(参数1, 参数2=默认值):
    """一句话说明它做什么（文档字符串）"""
    ...计算...
    return 结果
```

- **参数**是放进去的东西，**return** 是交出来的结果；
- 有默认值的参数可以不传：`commission(amount)` 等价于 `commission(amount, rate=0.0003)`；
- 函数里的变量只在函数内部有效（“局部变量”），不会影响外面。

**`return` vs `print`**（新手最常混淆）：
`print` 只是**显示**给人看；`return` 才是把结果**交给**调用者继续用。一个只 print 不 return 的函数，返回值是 `None`。

**为什么要写函数？** 同样的计算要做 100 次（100 只股票），复制粘贴 100 遍必然出错；写成函数调用 100 次即可。后面所有单元的手写挑战都是“实现一个函数”。

**脚本的标准结构**：

```python
# 1. import
# 2. 参数（以后想改，只改这里）
# 3. 函数定义
# 4. 主流程：if __name__ == "__main__":   ← 直接运行这个文件时才执行
```

```python demo
# ===== 1. 参数：想换数据、换费率，只改这里 =====
PRICES = [10.0, 10.2, 10.5, 10.1, 10.8, 11.0, 10.7, 11.3, 11.6, 11.2]
NAME = "示例股票"

# ===== 2. 函数 =====
def daily_returns(prices):
    """输入价格列表，返回日收益列表（长度比价格少 1）"""
    return [prices[i] / prices[i - 1] - 1 for i in range(1, len(prices))]

def max_drawdown(prices):
    """最大回撤：从历史最高点下跌的最大幅度（负数）"""
    peak = prices[0]
    worst = 0.0
    for p in prices:
        peak = max(peak, p)
        worst = min(worst, p / peak - 1)
    return worst

def report(name, prices):
    """汇总统计，返回 dict（不负责打印——计算与展示分开）"""
    rets = daily_returns(prices)
    return {
        "name": name,
        "n_days": len(prices),
        "total_return": prices[-1] / prices[0] - 1,
        "up_days": sum(1 for r in rets if r > 0),
        "best_day": max(rets),
        "worst_day": min(rets),
        "max_drawdown": max_drawdown(prices),
    }

def print_report(rep):
    """只负责把 report 的结果好看地打印出来"""
    print(f"===== {rep['name']} 简易报告 =====")
    print(f"交易天数    {rep['n_days']}")
    print(f"区间收益    {rep['total_return']:+.2%}")
    print(f"上涨天数    {rep['up_days']} / {rep['n_days'] - 1}")
    print(f"最大单日涨  {rep['best_day']:+.2%}")
    print(f"最大单日跌  {rep['worst_day']:+.2%}")
    print(f"最大回撤    {rep['max_drawdown']:.2%}")

# ===== 3. 主流程 =====
if __name__ == "__main__":
    rep = report(NAME, PRICES)
    print_report(rep)

    # return 的好处：结果可以继续用来做判断
    if rep["max_drawdown"] < -0.03:
        print("⚠️ 回撤超过 3%，注意风险")

    # 对比：只 print 不 return 的函数，拿不到结果
    def bad_total(prices):
        print(prices[-1] / prices[0] - 1)
    result = bad_total(PRICES)
    print("bad_total 的返回值是：", result)
```

### 衔接：同样的事，用 pandas 只要几行

你刚才用循环手写的东西，正是下一个单元要用 pandas 做的事。先瞄一眼，**不需要现在看懂**：

```python demo
import pandas as pd

prices = pd.Series([10.0, 10.2, 10.5, 10.1, 10.8, 11.0, 10.7, 11.3, 11.6, 11.2])
rets = prices.pct_change()                        # = 你写的 daily_returns
print("区间收益", f"{prices.iloc[-1] / prices.iloc[0] - 1:+.2%}")
print("上涨天数", int((rets > 0).sum()))
print("最大回撤", f"{(prices / prices.cummax() - 1).min():.2%}")   # = 你写的 max_drawdown
```

```quiz
{"q": "这段代码会打印什么？", "code": "def f(x, n=2):\n    return x ** n\n\nprint(f(3), f(2, 3))", "options": ["9 8", "6 6", "9 6", "8 9"], "answer": 0, "explain": "`f(3)` 用默认 n=2，得 3² = 9；`f(2, 3)` 传入 n=3，得 2³ = 8。"}
```

```quiz
{"q": "下面函数 `f(3)` 的返回值是？\n`def f(x): print(x * 2)`", "options": ["6", "None（它只打印了 6，没有 return）", "报错", "\"6\""], "answer": 1, "explain": "屏幕上会出现 6，但函数交出去的结果是 None。需要结果继续计算时一定要 return。"}
```

```quiz
{"q": "`def fee(amount, rate=0.0003): return amount * rate`，调用 `fee(10000)` 得到？", "options": ["报错：少了参数", "3.0", "0.0003", "10000"], "answer": 1, "explain": "没传 rate 时使用默认值 0.0003，10000 × 0.0003 = 3.0。"}
```

```quiz
{"q": "为什么示例里把 `report`（计算）和 `print_report`（展示）分成两个函数？", "options": ["没有原因，写在一起也一样", "计算结果可以被别的代码复用（比如做判断、存文件、做检查），展示方式也能单独修改", "Python 规定必须这样", "为了让代码更长"], "answer": 1, "explain": "“计算与展示分离”是写出可测试、可复用代码的第一步。后面所有手写挑战的自动检查，检查的都是 return 的结果。"}
```

## 2. 仿写：把脚本改成你的版本

```python mimic
PRICES = [20.0, 19.6, 19.9, 20.5, 21.2, 20.8, 21.5]
NAME = "我的股票"

def daily_returns(prices):
    return [prices[i] / prices[i - 1] - 1 for i in range(1, len(prices))]

def report(name, prices):
    rets = daily_returns(prices)
    return {
        "name": name,
        "total_return": prices[-1] / prices[0] - 1,
        "up_days": sum(1 for r in rets if r > 0),
    }

# TODO 1：把 PRICES 换成你自己编的 10 个价格，NAME 换成你喜欢的名字
# TODO 2：在 report 里加一项 "avg_return"：日收益的平均值（sum(rets) / len(rets)）
# TODO 3：写一个函数 fee(amount, rate=0.0003, min_fee=5)，返回 max(amount * rate, min_fee)，并测试 fee(10000) 和 fee(100000)

rep = report(NAME, PRICES)
for key, value in rep.items():
    print(key, "=", value)
```

把这段代码复制到本地的 `my_report.py`，用 `python my_report.py` 运行——**这就是本单元要求的产出：修改并运行一段脚本、打印输出数据**。

## 3. 手写挑战（本单元毕业题）

从空白写出两个函数：

1. `daily_returns(prices)`：返回日收益列表；价格少于 2 个时返回空列表。
2. `summary(prices)`：返回 dict，包含以下键：
   - `"n_days"`：价格个数
   - `"total_return"`：`最后价 / 第一价 - 1`
   - `"up_days"`：日收益 > 0 的天数
   - `"best_day"`：最大日收益
   - `"worst_day"`：最小日收益

```python challenge
def daily_returns(prices):
    pass

def summary(prices):
    pass

if __name__ == "__main__":
    print(summary([10, 10.5, 10.2, 11]))
```

```python check
_r = daily_returns([10, 11, 9.9])
assert isinstance(_r, list) and len(_r) == 2, f"daily_returns 应返回长度 2 的列表，你的是 {_r}"
assert abs(_r[0] - 0.1) < 1e-9 and abs(_r[1] + 0.1) < 1e-9, f"日收益应为 [0.1, -0.1]，你的是 {_r}"
assert daily_returns([10]) == [] and daily_returns([]) == [], "价格少于 2 个时应返回空列表"
_s = summary([10, 10.5, 10.2, 11])
assert isinstance(_s, dict), "summary 应返回 dict"
for _k in ["n_days", "total_return", "up_days", "best_day", "worst_day"]:
    assert _k in _s, f"summary 结果缺少键 {_k!r}"
assert _s["n_days"] == 4 and abs(_s["total_return"] - 0.1) < 1e-9, "n_days 或 total_return 不对"
assert _s["up_days"] == 2, f"上涨天数应为 2，你的是 {_s['up_days']}"
assert abs(_s["best_day"] - (11 / 10.2 - 1)) < 1e-9 and abs(_s["worst_day"] - (10.2 / 10.5 - 1)) < 1e-9, "best_day / worst_day 不对"
print("✅ 全部检查通过 —— 基础单元毕业！")
```

```python solution
def daily_returns(prices):
    rets = []
    for i in range(1, len(prices)):
        rets.append(prices[i] / prices[i - 1] - 1)
    return rets

def summary(prices):
    rets = daily_returns(prices)
    up = 0
    for r in rets:
        if r > 0:
            up += 1
    return {
        "n_days": len(prices),
        "total_return": prices[-1] / prices[0] - 1,
        "up_days": up,
        "best_day": max(rets),
        "worst_day": min(rets),
    }

if __name__ == "__main__":
    print(summary([10, 10.5, 10.2, 11]))
```

## 小结 & 和后面单元的衔接

| 本单元学到的 | 后面在哪里用 |
|---|---|
| 代码的读法与符号（00-1） | 读懂后面每一段示例代码的前提 |
| 本地环境（00-7 选做） | 所有单元的本地练习、`practice/` 与 `notebooks/` |
| 变量、f-string | 每一节的结果打印（`:.2%`、`:,.2f`） |
| if / elif | 0-2 异常值判断、B-1 交易信号、A-5 风控规则 |
| for / while、累加器 | B-3 最大回撤、A-2 时序切分、C-3 TF-IDF 词频统计 |
| list / dict | C 单元文本与 JSON 解析；pandas 的 Series / DataFrame |
| 函数、return | **所有手写挑战都是“实现一个函数”** |

> 🎉 **基础单元完成！**（00-7 本地环境是选做，面试前再做也行）下一站：**前置单元 0-1**，用 pandas 处理真正的行情表。后面遇到看不懂的语法，随时回到这里对应的小节复习——这个单元就是为“穿插巩固”设计的。
