# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

# 在这里写你的代码

name = None
daily_hours = None
weeks = None
total_hours = None


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
assert isinstance(name, str) and len(name) > 0, "name 应该是一个非空字符串，例如 name = \"小明\""
assert isinstance(daily_hours, (int, float)) and 1 <= daily_hours <= 2, "daily_hours 应该是 1~2 之间的数字"
assert weeks == 4, "weeks 应等于 4"
assert total_hours == daily_hours * 7 * weeks, "total_hours 应该等于 daily_hours * 7 * weeks"
print("✅ 全部检查通过")
