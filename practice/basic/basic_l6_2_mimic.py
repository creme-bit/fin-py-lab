# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

PRICES = [20.0, 19.6, 19.9, 20.5, 21.2, 20.8, 21.5]
NAME = "我的股票"

def daily_returns(prices):
    return [prices[i] / prices[i - 1] - 1 for i in range(1, len(prices))]

def report(name, prices):
    rets = daily_returns(prices)
    return {
        "name": name,
        "total_return": prices[-1] / prices[0] - 1,
        "up_days": sum(1 for r in rets if r > 0),
    }

# TODO 1：把 PRICES 换成你自己编的 10 个价格，NAME 换成你喜欢的名字
# TODO 2：在 report 里加一项 "avg_return"：日收益的平均值（sum(rets) / len(rets)）
# TODO 3：写一个函数 fee(amount, rate=0.0003, min_fee=5)，返回 max(amount * rate, min_fee)，并测试 fee(10000) 和 fee(100000)

rep = report(NAME, PRICES)
for key, value in rep.items():
    print(key, "=", value)
