# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

def classify(ret):
    # 在这里写 if / elif / else，每个分支用 return 返回结果
    pass

print(classify(0.06), classify(-0.02))


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_cases = {0.06: "大涨", 0.05: "大涨", 0.049: "上涨", 0.0001: "上涨", 0: "平盘", -0.01: "下跌", -0.049: "下跌", -0.05: "大跌", -0.2: "大跌"}
for _r, _exp in _cases.items():
    _got = classify(_r)
    assert _got == _exp, f"classify({_r}) 应返回 {_exp!r}，你的返回 {_got!r}（注意边界：>= 还是 >）"
print("✅ 全部检查通过")
