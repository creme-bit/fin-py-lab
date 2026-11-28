# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

name = "小明"
daily_hours = 1.5
days = 28

# TODO 1：把 name 改成你的名字，daily_hours 改成 2，days 改成 30
# TODO 2：新增一个变量 lessons = 24（课程节数），并算出 hours_per_lesson = total / lessons
total = daily_hours * days

print(f"{name} 的学习计划：")
print(f"  每天 {daily_hours} 小时 × {days} 天 = {total} 小时")
# TODO 3：在下面加一行，打印每节课平均能分到多少小时（保留 1 位小数：{hours_per_lesson:.1f}）
