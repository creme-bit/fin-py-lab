# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

def nav_curve(returns):
    navs = []
    # 用 for 循环逐日计算，并用 navs.append(值) 把每天的净值放进列表
    return navs

def years_to_target(rate, target):
    # 用 while 循环
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_n = nav_curve([0.1, -0.1, 0.05])
assert isinstance(_n, list) and len(_n) == 3, f"应返回长度为 3 的列表，你的是 {_n}"
assert abs(_n[0] - 1.1) < 1e-9 and abs(_n[1] - 0.99) < 1e-9 and abs(_n[2] - 1.0395) < 1e-9, f"净值应为 [1.1, 0.99, 1.0395]，你的是 {_n}"
assert nav_curve([]) == [], "空列表应返回空列表"
assert years_to_target(0.08, 2) == 10, f"年化 8% 翻倍需要 10 年（1.08^9≈1.999），你的是 {years_to_target(0.08, 2)}"
assert years_to_target(0.10, 2) == 8, "年化 10% 翻倍需要 8 年"
assert years_to_target(0.05, 1) == 0, "目标是 1 时不需要等待，应返回 0"
print("✅ 全部检查通过")
