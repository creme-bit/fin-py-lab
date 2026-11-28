> 🎯 **本节目标**：会用 **list（列表）** 存一串价格、用 **dict（字典）** 存“代码 → 持仓”的对应关系；会取值、切片、增删改、遍历；能算出一个小组合的市值和占比。

## 1. 理解：两种最常用的容器

| | list 列表 | dict 字典 |
|---|---|---|
| 写法 | `[10.2, 10.5, 10.1]` | `{"600001": 1000, "000002": 500}` |
| 怎么取 | 按**位置**：`prices[0]` | 按**键**：`holdings["600001"]` |
| 适合 | 有顺序的一串数据（每日价格） | 一一对应的数据（代码 → 股数） |
| 金融例子 | 收盘价序列、收益序列 | 持仓、最新价、因子值 |

**list 必会操作**
- 位置从 **0** 开始；`[-1]` 是最后一个；
- 切片 `prices[1:4]` 取第 1~3 个（左闭右开）；`prices[-3:]` 取最后 3 个；
- `append` 追加、`len` 长度、`sum / max / min` 统计、`sorted` 排序；
- **列表推导式**：`[p * 2 for p in prices]`——把 for 循环写成一行。

**dict 必会操作**
- `d[key]` 取值（键不存在会报 `KeyError`）；`d.get(key, 默认值)` 更安全；
- `d[key] = value` 新增或修改；`key in d` 判断是否存在；
- `for k, v in d.items():` 同时遍历键和值。

```python demo
# ===== list：一只股票 6 天的收盘价 =====
prices = [10.0, 10.2, 10.5, 10.1, 10.8, 11.0]
print("第一天:", prices[0], "| 最后一天:", prices[-1], "| 共", len(prices), "天")
print("前 3 天:", prices[:3], "| 最近 3 天:", prices[-3:])
print("最高:", max(prices), "最低:", min(prices), "均价:", round(sum(prices) / len(prices), 3))

prices.append(11.3)                       # 新的一天
print("追加后:", prices)

# 日收益率：今天 / 昨天 - 1（注意第 i 天要和第 i-1 天比，所以从 1 开始）
rets = [prices[i] / prices[i - 1] - 1 for i in range(1, len(prices))]
print("日收益:", [f"{r:+.2%}" for r in rets])

# ===== dict：持仓与最新价 =====
holdings = {"600001": 1000, "000002": 500, "300003": 2000}   # 代码 → 股数
last_price = {"600001": 12.5, "000002": 30.2, "300003": 8.8}  # 代码 → 最新价

print("\n持有 000002：", holdings["000002"], "股")
holdings["688004"] = 300                  # 新买入一只
last_price["688004"] = 45.0
holdings["300003"] -= 500                 # 减仓
print("是否持有 601999？", "601999" in holdings, "| 安全取值：", holdings.get("601999", 0))

# 遍历计算市值
values = {}
for code, shares in holdings.items():
    values[code] = shares * last_price[code]
total = sum(values.values())
print(f"\n组合总市值 {total:,.0f} 元")
for code, v in sorted(values.items(), key=lambda kv: kv[1], reverse=True):   # 按市值从大到小
    print(f"  {code}  市值 {v:>10,.0f}  占比 {v / total:6.1%}")

# ===== list 里装 dict：最常见的“表格”形状 =====
trades = [
    {"code": "600001", "side": "买入", "price": 12.3, "shares": 500},
    {"code": "000002", "side": "卖出", "price": 30.5, "shares": 200},
]
for t in trades:
    print(f"{t['side']} {t['code']} {t['shares']} 股 @ {t['price']}")
print("提示：这种“list 里装 dict”的数据，pd.DataFrame(trades) 一行就能变成表格——前置单元会用到。")
```

```quiz
{"q": "这段代码会打印什么？", "code": "prices = [10, 11, 12, 13, 14]\nprint(prices[-2:], len(prices[1:3]))", "options": ["[13, 14] 2", "[14] 2", "[13, 14] 3", "[12, 13, 14] 2"], "answer": 0, "explain": "`[-2:]` 取最后两个；`[1:3]` 取位置 1、2，共 2 个（左闭右开）。"}
```

```quiz
{"q": "`prices = [10, 11, 12, 13, 14]`，`prices[1:3]` 是？", "options": ["[10, 11, 12]", "[11, 12]", "[11, 12, 13]", "[12, 13]"], "answer": 1, "explain": "位置从 0 开始，切片左闭右开：取位置 1 和 2。"}
```

```quiz
{"q": "`holdings = {\"600001\": 1000}`，执行 `holdings[\"000002\"]` 会怎样？", "options": ["返回 0", "返回 None", "报 KeyError", "自动新增这个键"], "answer": 2, "explain": "取不存在的键会报错。不确定是否存在时用 `holdings.get(\"000002\", 0)`。"}
```

```quiz
{"q": "存“每只股票的最新价”，用哪种容器更合适？", "options": ["list：[12.5, 30.2, 8.8]", "dict：{\"600001\": 12.5, ...}", "一个字符串", "都一样"], "answer": 1, "explain": "按代码查价格是“一一对应”关系，dict 一步就能查到；list 只能靠位置，股票一多就容易错位。"}
```

## 2. 仿写：调仓并重新计算

```python mimic
holdings = {"600001": 1000, "000002": 500, "300003": 2000}
last_price = {"600001": 12.5, "000002": 30.2, "300003": 8.8}

# TODO 1：卖出全部 300003（提示：del holdings["300003"]，或者用 holdings.pop("300003")）
# TODO 2：买入 "601005" 800 股，最新价 15.6（两个字典都要加）
# TODO 3：把下面的循环改成同时打印每只股票的“占比”

total = 0
for code, shares in holdings.items():
    value = shares * last_price[code]
    total += value
    print(code, shares, "股，市值", value)
print("总市值", total)
```

## 3. 手写挑战

1. `market_values(holdings, prices)`：返回新字典 `{代码: 市值}`。**没有价格的股票跳过**（不要报错）。
2. `largest_position(values)`：输入上一步的市值字典，返回市值最大的 `(代码, 市值)` 元组；字典为空时返回 `None`。

```python challenge
def market_values(holdings, prices):
    pass

def largest_position(values):
    pass
```

```python check
_h = {"A": 100, "B": 200, "C": 50, "D": 10}
_p = {"A": 10.0, "B": 3.0, "C": 30.0}             # D 没有价格
_v = market_values(_h, _p)
assert isinstance(_v, dict), "market_values 应返回 dict"
assert _v == {"A": 1000.0, "B": 600.0, "C": 1500.0}, f"市值不对或没有跳过缺价股票：{_v}"
assert "A" in _h and _h["A"] == 100 and "D" in _h, "不要修改传入的 holdings"
assert largest_position(_v) == ("C", 1500.0), f"最大持仓应为 ('C', 1500.0)，你的是 {largest_position(_v)}"
assert largest_position({}) is None, "空字典应返回 None"
print("✅ 全部检查通过")
```

```python solution
def market_values(holdings, prices):
    values = {}
    for code, shares in holdings.items():
        if code in prices:
            values[code] = shares * prices[code]
    return values

def largest_position(values):
    if not values:
        return None
    best_code = None
    for code, v in values.items():
        if best_code is None or v > values[best_code]:
            best_code = code
    return (best_code, values[best_code])
    # 进阶一行写法：max(values.items(), key=lambda kv: kv[1])

print(largest_position(market_values({"A": 100, "B": 200}, {"A": 10.0, "B": 3.0})))
```

## 小结

- list 按位置、dict 按键；“list 里装 dict”就是一张表。
- 切片左闭右开、位置从 0 开始——和 `range` 是同一个规则。
- 下一个单元开始用 pandas：`Series` 可以看成“带标签的 list”，`DataFrame` 可以看成“很多列组成的表”，今天的直觉全都用得上。

> ✅ **下一步**：用函数把代码组织起来，写出本单元的第一个完整小脚本。
