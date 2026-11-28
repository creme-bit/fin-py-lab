> 🎯 **本节目标**：会写 `if / elif / else`，会用比较运算和 `and / or / not` 组合条件；能写出“按涨跌幅分类”和“贷款审批规则”这类金融判断逻辑。

## 1. 理解：让程序按条件走不同的路

```python
if 条件1:
    条件1 成立时做的事        # ← 必须缩进 4 个空格
elif 条件2:
    条件1 不成立、条件2 成立时做的事
else:
    以上都不成立时做的事
```

三个要点：
- 条件后面有**英文冒号** `:`；下面的代码**缩进 4 个空格**，缩进就是 Python 的“代码块”；
- 从上往下检查，**命中第一个就停**，所以范围要从严到宽排列；
- 比较运算：`>  <  >=  <=  ==（等于）  !=（不等于）`。注意 `=` 是赋值，`==` 才是比较。

组合条件：`and`（并且）、`or`（或者）、`not`（取反）。

```python demo
ret = -0.035                       # 今天的涨跌幅：-3.5%

if ret >= 0.05:
    label = "大涨"
elif ret > 0:
    label = "上涨"
elif ret == 0:
    label = "平盘"
elif ret > -0.05:
    label = "下跌"
else:
    label = "大跌"
print(f"涨跌幅 {ret:.1%} → {label}")

# 组合条件：一个简单的贷款审批规则
age = 22
income = 6000            # 月收入
debt_ratio = 0.65        # 负债率
has_overdue = False      # 近期是否有逾期

if has_overdue:
    decision = "拒绝：近期有逾期"
elif age < 18 or age > 65:
    decision = "拒绝：年龄不符"
elif income >= 5000 and debt_ratio < 0.5:
    decision = "通过"
elif income >= 5000 and debt_ratio < 0.7:
    decision = "人工复核"
else:
    decision = "拒绝：收入或负债不达标"
print("审批结果：", decision)

# 一行写法（条件表达式），适合简单的二选一
direction = "买入" if ret < -0.03 else "观望"
print("均值回归信号：", direction)
```

```quiz
{"q": "这段代码会打印什么？", "code": "ret = 0.03\nif ret > 0.05:\n    print(\"A\")\nelif ret > 0:\n    print(\"B\")\nelse:\n    print(\"C\")", "options": ["A", "B", "C", "B 和 C"], "answer": 1, "explain": "0.03 不大于 0.05，但大于 0，命中 elif 后立即停止。"}
```

```quiz
{"q": "`ret = 0.08` 时，下面代码输出什么？\n`if ret > 0: print('上涨')`  `elif ret > 0.05: print('大涨')`", "options": ["上涨", "大涨", "上涨 和 大涨", "什么都不输出"], "answer": 0, "explain": "if/elif 命中第一个就停。0.08 > 0 已经成立，后面的 elif 不再检查。所以范围要**从严到宽**写：先判断 > 0.05，再判断 > 0。"}
```

```quiz
{"q": "想表达“收入 ≥ 5000 并且没有逾期”，正确写法是？", "options": ["income >= 5000 or not has_overdue", "income >= 5000 and not has_overdue", "income => 5000 and has_overdue == False", "income >= 5000 & has_overdue"], "answer": 1, "explain": "“并且”用 `and`，“没有”用 `not`。`=>` 不是合法写法。（`&` 在 pandas 里会用到，但普通判断用 `and`。）"}
```
```quiz
{"q": "`if price = 10:` 运行会怎样？", "options": ["判断 price 是否等于 10", "SyntaxError：比较要用 ==，= 是赋值", "把 price 设成 10", "正常运行"], "answer": 1, "explain": "这是新手最常见的错误之一。"}
```
## 2. 仿写：改分类阈值、加一条风控规则

```python mimic
ret = 0.021

# TODO 1：把“大涨 / 大跌”的阈值从 5% 改成 7%
if ret >= 0.05:
    label = "大涨"
elif ret > 0:
    label = "上涨"
elif ret == 0:
    label = "平盘"
elif ret > -0.05:
    label = "下跌"
else:
    label = "大跌"
print(f"{ret:.1%} → {label}")

# TODO 2：加一条规则：如果是“大涨”且成交量 volume_ratio > 3（放量 3 倍），打印 "警惕：放量大涨"
volume_ratio = 3.5
```

## 3. 手写挑战

> 💡 下面用到了 `def`（函数），你现在只需要把它当成一个“可以重复使用的代码框”：`ret` 是放进来的数值，`return` 后面是交出去的结果。下一节之后会细讲。

实现 `classify(ret)`，按下列规则返回字符串：

| 条件 | 返回 |
|---|---|
| `ret >= 0.05` | `"大涨"` |
| `0 < ret < 0.05` | `"上涨"` |
| `ret == 0` | `"平盘"` |
| `-0.05 < ret < 0` | `"下跌"` |
| `ret <= -0.05` | `"大跌"` |

```python challenge
def classify(ret):
    # 在这里写 if / elif / else，每个分支用 return 返回结果
    pass

print(classify(0.06), classify(-0.02))
```

```python check
_cases = {0.06: "大涨", 0.05: "大涨", 0.049: "上涨", 0.0001: "上涨", 0: "平盘", -0.01: "下跌", -0.049: "下跌", -0.05: "大跌", -0.2: "大跌"}
for _r, _exp in _cases.items():
    _got = classify(_r)
    assert _got == _exp, f"classify({_r}) 应返回 {_exp!r}，你的返回 {_got!r}（注意边界：>= 还是 >）"
print("✅ 全部检查通过")
```

```python solution
def classify(ret):
    if ret >= 0.05:
        return "大涨"
    elif ret > 0:
        return "上涨"
    elif ret == 0:
        return "平盘"
    elif ret > -0.05:
        return "下跌"
    else:
        return "大跌"

for r in [0.06, 0.01, 0, -0.03, -0.08]:
    print(r, classify(r))
```

## 小结

- if/elif 从上往下，命中即停——**边界条件**（`>=` 还是 `>`）是最容易错的地方，也是面试官最爱看的地方。
- 后面单元里的“风控规则”“交易信号”本质上都是条件判断，只是 pandas 帮你一次判断一整列。

> ✅ **下一步**：循环——让程序把同一件事做 250 遍（一年的交易日）。
