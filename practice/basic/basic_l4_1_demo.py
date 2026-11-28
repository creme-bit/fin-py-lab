# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
