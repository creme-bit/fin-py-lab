# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

daily_returns = [0.02, 0.01, -0.03, -0.02, 0.015, 0.025, -0.01]

nav = 1.0
peak = 1.0                 # 历史最高净值
for day, r in enumerate(daily_returns, start=1):
    nav *= 1 + r
    # TODO 1：如果 nav 比 peak 大，就更新 peak = nav
    # TODO 2：计算当日回撤 drawdown = nav / peak - 1，并打印出来（格式 :.2%）
    print(f"第{day}天 净值 {nav:.4f}")

# TODO 3（选做）：再用一个变量 max_dd 记录最小（最负）的回撤，循环结束后打印
