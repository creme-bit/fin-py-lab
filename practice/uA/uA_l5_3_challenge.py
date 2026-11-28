# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def lift_table(y, score, n_bins=10):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_rng = np.random.default_rng(8)
_y = pd.Series((_rng.uniform(size=3000) < 0.08).astype(int))
_s = pd.Series(_rng.normal(size=3000) + 1.5 * _y)
_t = lift_table(_y, _s, n_bins=10)
assert isinstance(_t, pd.DataFrame), "应返回 DataFrame"
assert list(_t.columns) == ["n", "n_bad", "bad_rate", "lift", "cum_bad_pct"], f"列名/顺序不对：{list(_t.columns)}"
assert list(_t.index) == list(range(1, 11)) and _t.index.name == "bin", "索引应为 bin=1..10"
assert _t["n"].sum() == 3000 and _t["n_bad"].sum() == _y.sum(), "样本数 / 违约数合计不对"
_ref_bin = 10 - pd.qcut(_s.rank(method="first"), 10, labels=False)
_top = _y[_ref_bin == 1]
assert _t.loc[1, "n_bad"] == _top.sum(), "第 1 组应是分数最高的 10%（记得翻转箱号）"
assert np.isclose(_t.loc[1, "lift"], _top.mean() / _y.mean()), "lift = 组内坏账率 / 整体坏账率"
assert np.isclose(_t["cum_bad_pct"].iloc[-1], 1.0), "cum_bad_pct 最后一组应为 1"
assert _t["cum_bad_pct"].is_monotonic_increasing, "cum_bad_pct 应单调递增"
assert _t.loc[1, "bad_rate"] > _t.loc[10, "bad_rate"], "高分组坏账率应高于低分组"
print("✅ 全部检查通过")
print(_t.round(3))
