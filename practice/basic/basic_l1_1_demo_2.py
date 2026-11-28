# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import traceback
try:                               # try / except 只是为了让演示“报错后还能把报错打印出来”，现在不用懂
    price = 10
    print("价格是", price)
    print("数量是", quantity)      # quantity 从来没定义过 → 报错
except Exception:
    traceback.print_exc()          # 把报错信息原样打印出来
