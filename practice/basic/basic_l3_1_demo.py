# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

ret = -0.035                       # 今天的涨跌幅：-3.5%

if ret >= 0.05:
    label = "大涨"
elif ret > 0:
    label = "上涨"
elif ret == 0:
    label = "平盘"
elif ret > -0.05:
    label = "下跌"
else:
    label = "大跌"
print(f"涨跌幅 {ret:.1%} → {label}")

# 组合条件：一个简单的贷款审批规则
age = 22
income = 6000            # 月收入
debt_ratio = 0.65        # 负债率
has_overdue = False      # 近期是否有逾期

if has_overdue:
    decision = "拒绝：近期有逾期"
elif age < 18 or age > 65:
    decision = "拒绝：年龄不符"
elif income >= 5000 and debt_ratio < 0.5:
    decision = "通过"
elif income >= 5000 and debt_ratio < 0.7:
    decision = "人工复核"
else:
    decision = "拒绝：收入或负债不达标"
print("审批结果：", decision)

# 一行写法（条件表达式），适合简单的二选一
direction = "买入" if ret < -0.03 else "观望"
print("均值回归信号：", direction)
