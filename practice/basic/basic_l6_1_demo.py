# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

# ===== 1. 参数：想换数据、换费率，只改这里 =====
PRICES = [10.0, 10.2, 10.5, 10.1, 10.8, 11.0, 10.7, 11.3, 11.6, 11.2]
NAME = "示例股票"

# ===== 2. 函数 =====
def daily_returns(prices):
    """输入价格列表，返回日收益列表（长度比价格少 1）"""
    return [prices[i] / prices[i - 1] - 1 for i in range(1, len(prices))]

def max_drawdown(prices):
    """最大回撤：从历史最高点下跌的最大幅度（负数）"""
    peak = prices[0]
    worst = 0.0
    for p in prices:
        peak = max(peak, p)
        worst = min(worst, p / peak - 1)
    return worst

def report(name, prices):
    """汇总统计，返回 dict（不负责打印——计算与展示分开）"""
    rets = daily_returns(prices)
    return {
        "name": name,
        "n_days": len(prices),
        "total_return": prices[-1] / prices[0] - 1,
        "up_days": sum(1 for r in rets if r > 0),
        "best_day": max(rets),
        "worst_day": min(rets),
        "max_drawdown": max_drawdown(prices),
    }

def print_report(rep):
    """只负责把 report 的结果好看地打印出来"""
    print(f"===== {rep['name']} 简易报告 =====")
    print(f"交易天数    {rep['n_days']}")
    print(f"区间收益    {rep['total_return']:+.2%}")
    print(f"上涨天数    {rep['up_days']} / {rep['n_days'] - 1}")
    print(f"最大单日涨  {rep['best_day']:+.2%}")
    print(f"最大单日跌  {rep['worst_day']:+.2%}")
    print(f"最大回撤    {rep['max_drawdown']:.2%}")

# ===== 3. 主流程 =====
if __name__ == "__main__":
    rep = report(NAME, PRICES)
    print_report(rep)

    # return 的好处：结果可以继续用来做判断
    if rep["max_drawdown"] < -0.03:
        print("⚠️ 回撤超过 3%，注意风险")

    # 对比：只 print 不 return 的函数，拿不到结果
    def bad_total(prices):
        print(prices[-1] / prices[0] - 1)
    result = bad_total(PRICES)
    print("bad_total 的返回值是：", result)
