# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

holdings = {"600001": 1000, "000002": 500, "300003": 2000}
last_price = {"600001": 12.5, "000002": 30.2, "300003": 8.8}

# TODO 1：卖出全部 300003（提示：del holdings["300003"]，或者用 holdings.pop("300003")）
# TODO 2：买入 "601005" 800 股，最新价 15.6（两个字典都要加）
# TODO 3：把下面的循环改成同时打印每只股票的“占比”

total = 0
for code, shares in holdings.items():
    value = shares * last_price[code]
    total += value
    print(code, shares, "股，市值", value)
print("总市值", total)
