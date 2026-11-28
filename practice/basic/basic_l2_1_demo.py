# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
