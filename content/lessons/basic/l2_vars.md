> 🎯 **本节目标**：掌握四种基本数据类型（整数、小数、文字、真假）、算术运算和 **f-string 格式化输出**；能用变量算出一笔股票交易的成交额和手续费。
> 如果对 `=`、引号、括号这些符号还不熟，先看 00-1 的速查表。

## 1. 理解：变量就是“贴了名字的盒子”

`price = 12.5` 读作“把 12.5 放进名叫 `price` 的盒子”。之后写 `price` 就代表 12.5；重新赋值，盒子里的东西就换了。

**四种最常用的类型**

| 类型 | 例子 | 金融里的用途 |
|---|---|---|
| `int` 整数 | `1500` | 股数、天数 |
| `float` 小数 | `12.34`、`0.0003` | 价格、收益率、费率 |
| `str` 文字 | `"600000"`、`"买入"` | 股票代码、方向 |
| `bool` 真假 | `True` / `False` | 是否停牌、是否触发风控 |

> ⚠️ 股票代码要用**字符串** `"000001"`：写成整数 `000001` 会出错，开头的 0 也会丢。

**运算符**：`+ - * /`，`//` 整除，`%` 取余，`**` 乘方。
例如 1 手 = 100 股：`10000 // 100` 是能买的手数，`10000 % 100` 是零头。

**f-string 格式化**（以后每天都要用）：

| 写法 | 效果 | 用途 |
|---|---|---|
| `f"{x:.2f}"` | `12.35` | 价格保留 2 位 |
| `f"{x:,.2f}"` | `18,510.00` | 金额加千分位 |
| `f"{r:.2%}"` | `3.45%` | 收益率显示为百分比 |
| `f"{n:>8}"` | `    1500` | 右对齐，做表格 |

```python demo
code = "600001"            # 股票代码：字符串
price = 12.34              # 成交价：小数
shares = 1500              # 股数：整数
is_buy = True              # 方向：布尔值

amount = price * shares                     # 成交额
commission = amount * 0.0003                # 佣金：万分之三
print("成交额:", amount)
print("佣金:", commission)
print(f"代码 {code}，{'买入' if is_buy else '卖出'} {shares} 股，成交额 {amount:,.2f} 元，佣金 {commission:.2f} 元")

# 类型查看与转换
print(type(code), type(price), type(shares), type(is_buy))
text_price = "12.34"                        # 从文件或网页读进来的数字，常常是“文字”
print(float(text_price) * 2)                # 先 float() 转成数字再计算
print(int("1500") + 1, str(1500) + "股")

# 整除与取余：10000 元，股价 12.34，最多买几手（1 手 = 100 股）？
cash = 10000
max_shares = int(cash // price)             # 最多能买的股数
lots = max_shares // 100                    # 手数
print(f"最多 {max_shares} 股 → {lots} 手，即 {lots * 100} 股，剩余现金 {cash - lots * 100 * price:.2f} 元")

# 小数精度：计算机里的小数有微小误差，比较时别直接用 ==
print(0.1 + 0.2, 0.1 + 0.2 == 0.3, round(0.1 + 0.2, 10) == 0.3)

ret = 0.034512
print(f"收益率 {ret:.2%}，保留 4 位小数 {round(ret, 4)}")
```

```quiz
{"q": "这段代码会打印什么？", "code": "price = 12.5\nshares = 300\nprint(f\"{price * shares:,.1f}\")", "options": ["3750.0", "3,750.0", "3,750", "3750"], "answer": 1, "explain": "`:,` 加千分位，`.1f` 保留 1 位小数。"}
```

```quiz
{"q": "`\"10\" + 5` 运行结果是？", "options": ["15", "\"105\"", "报 TypeError：文字和数字不能直接相加", "\"15\""], "answer": 2, "explain": "要先转换类型：`int(\"10\") + 5` 得到 15；`\"10\" + str(5)` 得到 \"105\"。"}
```

```quiz
{"q": "`f\"{0.0523:.1%}\"` 的结果是？", "options": ["0.1%", "5.2%", "0.05", "5.23%"], "answer": 1, "explain": "`%` 格式会自动乘以 100 并加上百分号，`.1` 表示保留 1 位小数。"}
```

```quiz
{"q": "有 5,000 元，股价 23 元，1 手 = 100 股，最多能买几手？", "options": ["5000 / 23 / 100 约等于 2.17 手", "5000 // 23 // 100 = 2 手", "3 手", "217 手"], "answer": 1, "explain": "股数和手数都只能是整数，用 `//` 整除。5000 // 23 = 217 股，217 // 100 = 2 手。"}
```
## 2. 仿写：改成卖出，并加上印花税

```python mimic
price = 25.60
shares = 800
commission_rate = 0.0003      # 佣金费率：万三
stamp_tax_rate = 0.0005       # 印花税：只在卖出时收

amount = price * shares
commission = amount * commission_rate

# TODO 1：把股数改成 2000，价格改成 18.88
# TODO 2：新增 stamp_tax = amount * stamp_tax_rate
# TODO 3：卖出到手金额 net = amount - commission - stamp_tax，并在下面打印出来（千分位、2 位小数）
print(f"成交额 {amount:,.2f} 元")
print(f"佣金   {commission:,.2f} 元")
```

## 3. 手写挑战

券商规定佣金**最低收 5 元**（不足 5 元按 5 元收）。买入 `shares = 1500` 股，`price = 12.34` 元，佣金费率 `rate = 0.0003`：

1. 算出 `amount`（成交额）；
2. 算出 `commission`：`amount × rate` 和 `5` 取较大值（提示：内置函数 `max(a, b)`）；
3. 算出 `total_cost = amount + commission`；
4. 生成字符串 `summary`，内容为 `成交额 18,510.00 元，佣金 5.55 元`（数字用 f-string 格式化：千分位、2 位小数）。

```python challenge
shares = 1500
price = 12.34
rate = 0.0003

amount = None
commission = None
total_cost = None
summary = None

print(summary)
```

```python check
assert None not in (amount, commission, total_cost, summary), "还有变量是 None：把 amount / commission / total_cost / summary 都算出来"
assert abs(amount - 18510.0) < 1e-6, f"amount 应为 18510.0，你的是 {amount}"
assert abs(commission - 5.553) < 1e-6, f"commission 应为 5.553（18510×0.0003 大于 5），你的是 {commission}"
assert abs(total_cost - 18515.553) < 1e-6, "total_cost = amount + commission"
assert summary == "成交额 18,510.00 元，佣金 5.55 元", f"summary 格式不对，你的是：{summary!r}"
print("✅ 全部检查通过")
```

```python solution
shares = 1500
price = 12.34
rate = 0.0003

amount = price * shares
commission = max(amount * rate, 5)
total_cost = amount + commission
summary = f"成交额 {amount:,.2f} 元，佣金 {commission:,.2f} 元"
print(summary)
print(f"总成本 {total_cost:,.2f} 元")
```

## 小结

- 数字参与计算前要确认类型：读进来的“数字”常常是字符串。
- 金额 `:,.2f`、收益率 `:.2%`，这两个格式记住就够用。
- 小数比较不要直接 `==`，用 `round` 或允许一个很小的误差。

> ✅ **下一步**：让程序“做判断”——涨了怎么办、跌了怎么办。
