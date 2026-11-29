# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

# 这一整行都是注释，运行时会被忽略
price = 12.5            # 行尾也可以写注释：这里给 price 赋值

print("price")          # 有引号：打印出 price 这 5 个字母
print(price)            # 没引号：打印出 price 这个名字里存的值 12.5
print('单引号也行')
print("文字里想用单引号 ' 也可以，只要外面是双引号")
