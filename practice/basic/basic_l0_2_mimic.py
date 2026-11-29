# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

name = "星河科技"
price = 12.5
shares = 200

amount = price + shares        # TODO 1：这里应该是“乘”，把 + 改成正确的符号
print(name, "成交额：", amount)

codes = ["600001", "000002"]
print("第一只股票：", codes[1])  # TODO 2：现在打印的是第二只，改成取第一只

# TODO 3：在下面新增一行，用 f-string 打印：星河科技 买入 200 股
#         提示：print(f"{name} 买入 {shares} 股")

# TODO 4：故意把上面某个英文括号 ( 改成中文括号（，运行看看报什么错，再改回来
