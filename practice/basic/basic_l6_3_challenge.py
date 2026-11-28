# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

def daily_returns(prices):
    pass

def summary(prices):
    pass

if __name__ == "__main__":
    print(summary([10, 10.5, 10.2, 11]))


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_r = daily_returns([10, 11, 9.9])
assert isinstance(_r, list) and len(_r) == 2, f"daily_returns 应返回长度 2 的列表，你的是 {_r}"
assert abs(_r[0] - 0.1) < 1e-9 and abs(_r[1] + 0.1) < 1e-9, f"日收益应为 [0.1, -0.1]，你的是 {_r}"
assert daily_returns([10]) == [] and daily_returns([]) == [], "价格少于 2 个时应返回空列表"
_s = summary([10, 10.5, 10.2, 11])
assert isinstance(_s, dict), "summary 应返回 dict"
for _k in ["n_days", "total_return", "up_days", "best_day", "worst_day"]:
    assert _k in _s, f"summary 结果缺少键 {_k!r}"
assert _s["n_days"] == 4 and abs(_s["total_return"] - 0.1) < 1e-9, "n_days 或 total_return 不对"
assert _s["up_days"] == 2, f"上涨天数应为 2，你的是 {_s['up_days']}"
assert abs(_s["best_day"] - (11 / 10.2 - 1)) < 1e-9 and abs(_s["worst_day"] - (10.2 / 10.5 - 1)) < 1e-9, "best_day / worst_day 不对"
print("✅ 全部检查通过 —— 基础单元毕业！")
