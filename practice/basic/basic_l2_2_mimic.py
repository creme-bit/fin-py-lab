# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
