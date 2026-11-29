# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

print("第 1 步：开始")
print("第 2 步：计算 3 + 4 =", 3 + 4)
print("第 3 步：结束")
# 电脑从上往下执行：先打印第 1 行，再第 2 行，最后第 3 行
