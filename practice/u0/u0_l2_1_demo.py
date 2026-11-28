# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(0)
dates = pd.bdate_range("2023-01-02", periods=60)
close = 50 * np.exp(np.cumsum(rng.normal(0, 0.01, len(dates))))
df = pd.DataFrame({"close": close, "volume": rng.integers(1e5, 5e5, len(dates)).astype(float)}, index=dates)

# —— 人为埋入三种“脏数据” ——
df.iloc[10:13, :] = np.nan            # 停牌 3 天：价格、成交量都缺失
df.iloc[30, 0] = df.iloc[30, 0] * 10  # 录入错误：价格放大 10 倍
df.iloc[45, 1] = np.nan               # 只缺成交量

# 第一步永远是“看”：缺失统计
print("缺失个数：\n", df.isna().sum(), sep="")

# 第二步：用收益率的 MAD z-score 找异常跳变（价格本身有趋势，直接看价格不准）
ret = np.log(df["close"]).diff()
med = ret.median()
mad = (ret - med).abs().median() * 1.4826
z = (ret - med) / mad
print("\n|z| > 8 的日期：", list(z[z.abs() > 8].index.strftime("%Y-%m-%d")))
# 注意：一次录入错误会在“当天”和“第二天”各造成一次跳变

# 第三步：修复
clean = df.copy()
bad_day = df.index[30]
clean.loc[bad_day, "close"] = np.nan                 # 错误数据 → 先置空
clean["close"] = clean["close"].ffill(limit=5)       # 价格：前向填充，最多填 5 天
clean["volume"] = clean["volume"].fillna(0)          # 成交量：缺失视为 0
show(clean.iloc[8:15])
print("修复后缺失：", int(clean.isna().sum().sum()))

# 对比：插值会用到未来（3 个停牌日被“平滑”成了往后价格的方向）
print("\n停牌期 ffill 值：", clean["close"].iloc[10:13].round(2).tolist())
print("停牌期 interpolate 值（❌有未来信息）：", df["close"].interpolate().iloc[10:13].round(2).tolist())
