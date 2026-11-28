# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

shares = 1500
price = 12.34
rate = 0.0003

amount = None
commission = None
total_cost = None
summary = None

print(summary)


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
assert None not in (amount, commission, total_cost, summary), "还有变量是 None：把 amount / commission / total_cost / summary 都算出来"
assert abs(amount - 18510.0) < 1e-6, f"amount 应为 18510.0，你的是 {amount}"
assert abs(commission - 5.553) < 1e-6, f"commission 应为 5.553（18510×0.0003 大于 5），你的是 {commission}"
assert abs(total_cost - 18515.553) < 1e-6, "total_cost = amount + commission"
assert summary == "成交额 18,510.00 元，佣金 5.55 元", f"summary 格式不对，你的是：{summary!r}"
print("✅ 全部检查通过")
