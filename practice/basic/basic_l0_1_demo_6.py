# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

code = "sh600001"
print(code.upper())            # 文字的 upper 功能：变大写
print(code.startswith("sh"))   # 是否以 "sh" 开头 → True
print(len(code))               # len(...) 是通用功能：数长度

prices = [10.0, 10.5]
prices.append(11.2)            # 列表的 append 功能：在末尾追加一个
print(prices)

import math                    # 导入数学工具箱
print(math.sqrt(252))          # 工具箱的 sqrt 功能：开平方（年化波动率会用到）
