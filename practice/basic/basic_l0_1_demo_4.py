# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

print((1 + 2) * 3)                 # 圆括号：先算 1+2，再乘 3 → 9
prices = [10.0, 10.5, 11.2]        # 方括号：建一个列表，元素之间用逗号隔开
print(prices[0], prices[2])        # 方括号：取第 0 个和第 2 个（从 0 开始数！）

holdings = {"600001": 100, "000002": 300}   # 花括号：字典，冒号左边是“名字”，右边是“值”
print(holdings["000002"])                   # 用方括号 + 名字 取出对应的值

name = "星河科技"
print(f"{name} 今天收盘价 {prices[-1]} 元")    # f"..." 里的花括号：把变量的值插进文字
