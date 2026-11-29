# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

x = 10           # 赋值：x 变成 10
x = x + 5        # 先算右边 10 + 5 = 15，再放回 x
print("x 现在是", x)
x += 1           # 简写：x 再加 1
print("x 现在是", x)

print(7 / 2, 7 // 2, 7 % 2, 2 ** 3)     # 除、整除、取余、乘方
print(x == 16, x != 16, x > 20)          # 比较的结果是 True / False

print("10" + "5")    # 两段文字相加 = 拼接 → 105
print(10 + 5)        # 两个数字相加 = 计算 → 15
