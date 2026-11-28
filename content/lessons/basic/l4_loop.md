> 🎯 **本节目标**：会用 `for` 遍历数据、用 `range` 控制次数、用 `while` 循环到条件满足为止；能手算**复利净值**和“多少年翻倍”。

## 1. 理解：两种循环

**`for`：已知要处理哪些东西**——“对每一个……做……”

```python
for r in [0.01, -0.02, 0.03]:     # 依次把每个元素放进 r
    print(r)
```

**`while`：不知道要几次，只知道什么时候停**——“只要……就继续”

```python
while nav < 2:                    # 只要净值还没翻倍，就继续
    ...
```

常用搭配：
- `range(5)` → 0,1,2,3,4；`range(1, 6)` → 1~5；
- `enumerate(列表)` → 同时拿到**序号**和**值**；
- **累加器模式**：循环前先设 `total = 0`，循环里 `total = total + x`（简写 `total += x`）；
- `break` 立刻跳出循环；`continue` 跳过本次、进入下一次。

⚠️ `while` 一定要保证条件**会变成假**，否则就是死循环（网页会卡住，只能刷新）。

```python demo
daily_returns = [0.012, -0.008, 0.005, 0.021, -0.015, 0.003, -0.002]

# 1) for + 累加器：复利净值
nav = 1.0
for r in daily_returns:
    nav = nav * (1 + r)          # 每天在前一天的基础上乘以 (1 + 收益)
print(f"7 天后净值 {nav:.4f}，累计收益 {nav - 1:.2%}")

# 2) enumerate：同时拿到第几天
nav = 1.0
for day, r in enumerate(daily_returns, start=1):
    nav *= 1 + r
    flag = "▲" if r > 0 else "▼"
    print(f"第{day}天 {flag} {r:+.1%}  净值 {nav:.4f}")

# 3) 统计上涨天数、最大单日涨幅
up_days = 0
best = daily_returns[0]
for r in daily_returns:
    if r > 0:
        up_days += 1
    if r > best:
        best = r
print(f"上涨 {up_days} 天 / 共 {len(daily_returns)} 天；最大单日涨幅 {best:.1%}")

# 4) while：年化 8% 复利，多少年翻倍？
nav, years = 1.0, 0
while nav < 2:
    nav *= 1.08
    years += 1
print(f"年化 8%：第 {years} 年净值 {nav:.3f}，首次达到翻倍（经验法则 72/8≈9 年，是估算；1.08^9≈1.999 还差一点）")

# 5) break：遇到单日跌幅超过 1.2% 就止损
for day, r in enumerate(daily_returns, start=1):
    if r < -0.012:
        print(f"第{day}天跌幅 {r:.1%}，触发止损，停止后续交易")
        break
```

```quiz
{"q": "这段代码会打印什么？", "code": "nav = 1.0\nfor r in [0.5, -0.5]:\n    nav = nav * (1 + r)\nprint(nav)", "options": ["1.0", "0.75", "1.25", "0.5"], "answer": 1, "explain": "1 × 1.5 × 0.5 = 0.75。先涨 50% 再跌 50%，亏了 25%。"}
```

```quiz
{"q": "`for i in range(3): print(i)` 会打印什么？", "options": ["1 2 3", "0 1 2", "0 1 2 3", "3"], "answer": 1, "explain": "`range(3)` 从 0 开始，到 3 之前结束（不含 3）。Python 里“左闭右开”非常常见，切片也是这样。"}
```

```quiz
{"q": "收益序列 [10%, -10%]，复利净值是多少？", "options": ["1.00（涨跌抵消）", "0.99", "1.01", "0.90"], "answer": 1, "explain": "1 × 1.1 × 0.9 = 0.99。先涨 10% 再跌 10% 是亏钱的——这就是为什么净值要用连乘而不是收益相加。"}
```

```quiz
{"q": "下面哪种写法会造成死循环？", "options": ["while nav < 2: nav *= 1.05", "while nav < 2: nav *= 1.0", "for r in rets: nav *= 1 + r", "while years < 10: years += 1"], "answer": 1, "explain": "nav 乘以 1 永远不变，条件永远成立。写 while 时先问自己：循环体里有什么在推动条件变成 False？"}
```
## 2. 仿写：加一个最大回撤的“雏形”

```python mimic
daily_returns = [0.02, 0.01, -0.03, -0.02, 0.015, 0.025, -0.01]

nav = 1.0
peak = 1.0                 # 历史最高净值
for day, r in enumerate(daily_returns, start=1):
    nav *= 1 + r
    # TODO 1：如果 nav 比 peak 大，就更新 peak = nav
    # TODO 2：计算当日回撤 drawdown = nav / peak - 1，并打印出来（格式 :.2%）
    print(f"第{day}天 净值 {nav:.4f}")

# TODO 3（选做）：再用一个变量 max_dd 记录最小（最负）的回撤，循环结束后打印
```

做完这个，你已经写出了单元 B 里“最大回撤”的核心逻辑——后面会用 pandas 一行实现它。

## 3. 手写挑战

1. `nav_curve(returns)`：输入日收益列表，返回**每天的净值列表**（起始净值 1，第一个元素是第 1 天收盘后的净值）。例如 `[0.1, -0.1]` → `[1.1, 0.99]`（允许小数误差）。
2. `years_to_target(rate, target)`：年收益率 `rate`，从 1 开始复利，返回净值**首次 ≥ target** 需要的年数（整数）。

```python challenge
def nav_curve(returns):
    navs = []
    # 用 for 循环逐日计算，并用 navs.append(值) 把每天的净值放进列表
    return navs

def years_to_target(rate, target):
    # 用 while 循环
    pass
```

```python check
_n = nav_curve([0.1, -0.1, 0.05])
assert isinstance(_n, list) and len(_n) == 3, f"应返回长度为 3 的列表，你的是 {_n}"
assert abs(_n[0] - 1.1) < 1e-9 and abs(_n[1] - 0.99) < 1e-9 and abs(_n[2] - 1.0395) < 1e-9, f"净值应为 [1.1, 0.99, 1.0395]，你的是 {_n}"
assert nav_curve([]) == [], "空列表应返回空列表"
assert years_to_target(0.08, 2) == 10, f"年化 8% 翻倍需要 10 年（1.08^9≈1.999），你的是 {years_to_target(0.08, 2)}"
assert years_to_target(0.10, 2) == 8, "年化 10% 翻倍需要 8 年"
assert years_to_target(0.05, 1) == 0, "目标是 1 时不需要等待，应返回 0"
print("✅ 全部检查通过")
```

```python solution
def nav_curve(returns):
    navs = []
    nav = 1.0
    for r in returns:
        nav *= 1 + r
        navs.append(nav)
    return navs

def years_to_target(rate, target):
    nav, years = 1.0, 0
    while nav < target:
        nav *= 1 + rate
        years += 1
    return years

print(nav_curve([0.1, -0.1, 0.05]), years_to_target(0.08, 2))
```

## 小结

- `for` 处理“一组东西”，`while` 处理“直到某个条件”；累加器是最常用的模式。
- 你今天手写的净值、回撤，在单元 B 会变成 `(1 + r).cumprod()` 和 `nav / nav.cummax() - 1`——pandas 帮你把循环“藏”了起来，但原理完全一样，面试时常被要求手写循环版。

> ✅ **下一步**：list 与 dict——把多只股票、多天的数据装进容器里。
