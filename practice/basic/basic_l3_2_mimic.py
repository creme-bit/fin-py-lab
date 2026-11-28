# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

ret = 0.021

# TODO 1：把“大涨 / 大跌”的阈值从 5% 改成 7%
if ret >= 0.05:
    label = "大涨"
elif ret > 0:
    label = "上涨"
elif ret == 0:
    label = "平盘"
elif ret > -0.05:
    label = "下跌"
else:
    label = "大跌"
print(f"{ret:.1%} → {label}")

# TODO 2：加一条规则：如果是“大涨”且成交量 volume_ratio > 3（放量 3 倍），打印 "警惕：放量大涨"
volume_ratio = 3.5
