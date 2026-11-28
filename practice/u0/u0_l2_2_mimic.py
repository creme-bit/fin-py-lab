# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
# 一个“因子”横截面：100 只股票，大部分正常，混入 3 个极端值
factor = pd.Series(rng.normal(0, 1, 100), index=[f"S{i:03d}" for i in range(100)])
factor.iloc[[5, 20, 77]] = [15.0, -12.0, 30.0]

# 方法 1：3σ 截断
mu, sd = factor.mean(), factor.std()
clip_3sigma = factor.clip(mu - 3 * sd, mu + 3 * sd)

# 方法 2：分位数截断（winsorize）
# TODO 1：把 1%/99% 改成 2.5%/97.5%，看看被截掉的点有什么变化
lo, hi = factor.quantile([0.01, 0.99])
clip_q = factor.clip(lo, hi)

# 方法 3：MAD 截断
# TODO 2：把 n=3 改成 n=5，对比上下限
n = 3
med = factor.median()
mad = (factor - med).abs().median() * 1.4826
clip_mad = factor.clip(med - n * mad, med + n * mad)

result = pd.DataFrame({"原始": factor, "3σ": clip_3sigma, "分位数": clip_q, "MAD": clip_mad})
show(result.iloc[[5, 20, 77, 0, 1]])
print("3σ 上限 =", round(mu + 3 * sd, 2), "（被异常值撑大了！）| MAD 上限 =", round(med + n * mad, 2))
