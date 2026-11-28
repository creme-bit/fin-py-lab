# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
