# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

price = 12.5

if price > 10:                         # 冒号：下面有一块代码属于这个 if
    print("价格大于 10")               # 缩进 4 格：属于 if，条件成立才执行
    print("这一行也属于 if")
print("这一行没有缩进，总会执行")       # 回到最外层

for p in [9.8, 10.2, 11.0]:            # for 后面也是冒号 + 缩进
    print("逐个查看价格：", p)
