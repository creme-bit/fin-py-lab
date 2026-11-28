# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

def market_values(holdings, prices):
    pass

def largest_position(values):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_h = {"A": 100, "B": 200, "C": 50, "D": 10}
_p = {"A": 10.0, "B": 3.0, "C": 30.0}             # D 没有价格
_v = market_values(_h, _p)
assert isinstance(_v, dict), "market_values 应返回 dict"
assert _v == {"A": 1000.0, "B": 600.0, "C": 1500.0}, f"市值不对或没有跳过缺价股票：{_v}"
assert "A" in _h and _h["A"] == 100 and "D" in _h, "不要修改传入的 holdings"
assert largest_position(_v) == ("C", 1500.0), f"最大持仓应为 ('C', 1500.0)，你的是 {largest_position(_v)}"
assert largest_position({}) is None, "空字典应返回 None"
print("✅ 全部检查通过")
