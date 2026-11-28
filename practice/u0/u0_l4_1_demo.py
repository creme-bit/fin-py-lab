# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

rng = np.random.default_rng(10)
dates = pd.bdate_range("2023-01-02", periods=160)
codes = [f"S{i:02d}" for i in range(8)]
vols = np.linspace(0.008, 0.03, len(codes))                    # 每只股票波动不同
rets = rng.normal(0.0002, vols, size=(len(dates), len(codes)))
close = pd.DataFrame(100 * np.exp(np.cumsum(rets, axis=0)), index=dates, columns=codes)

daily_ret = close.pct_change()

mom_20 = close / close.shift(20) - 1                            # 20 日动量
mom_60_skip5 = close.shift(5) / close.shift(65) - 1             # 60 日动量，跳过最近 5 天
vol_20 = daily_ret.rolling(20).std() * np.sqrt(252)             # 20 日年化波动率

# 横截面 z-score：每一行（每一天）单独标准化
z_mom = mom_20.sub(mom_20.mean(axis=1), axis=0).div(mom_20.std(axis=1), axis=0)
# 横截面排名（0~1），对异常值更稳健
rank_mom = mom_20.rank(axis=1, pct=True)

print("最后一天各股票 20 日动量：")
show(pd.DataFrame({"mom_20": mom_20.iloc[-1], "z": z_mom.iloc[-1], "rank": rank_mom.iloc[-1], "vol_20": vol_20.iloc[-1]}))
print("每行 z-score 均值≈0、标准差≈1：", round(z_mom.iloc[-1].mean(), 6), round(z_mom.iloc[-1].std(), 6))

# 宽表 → 长表（机器学习的输入格式）
long = pd.DataFrame({"mom_20": mom_20.unstack(), "vol_20": vol_20.unstack()})  # 索引为 (code, date)
long = long.swaplevel().sort_index().dropna()
long.index.names = ["date", "code"]
show(long.head(6))
print("前 20 行动量为 NaN（窗口没攒够），这是正常的，不要填 0：", int(mom_20.iloc[:20].isna().all(axis=1).sum()), "行")
