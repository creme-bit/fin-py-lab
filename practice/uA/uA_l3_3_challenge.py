# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd

def auc_score(y, s):
    pass

def ks_score(y, s):
    pass

def rank_ic(factor, fwd_ret):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
from sklearn.metrics import roc_auc_score, roc_curve
_rng = np.random.default_rng(42)
_y = (_rng.uniform(size=2000) < 0.1).astype(int)
_s = np.round(_rng.normal(0, 1, 2000) + _y, 1)                    # 保留 1 位小数 → 大量并列分数
assert np.isclose(auc_score(_y, _s), roc_auc_score(_y, _s)), f"AUC 不对：{auc_score(_y, _s)} vs {roc_auc_score(_y, _s)}（并列处理？）"
assert np.isclose(auc_score(_y, -_s), 1 - roc_auc_score(_y, _s)), "分数取反后 AUC 应为 1-AUC"
_f, _t, _ = roc_curve(_y, _s)
assert np.isclose(ks_score(_y, _s), np.max(_t - _f)), f"KS 不对：{ks_score(_y, _s)} vs {np.max(_t - _f)}（并列分数要合并为一个阈值）"
_d = pd.bdate_range("2023-01-02", periods=30)
_fa = pd.DataFrame(_rng.normal(size=(30, 8)), index=_d, columns=list("ABCDEFGH"))
_fr = 0.5 * _fa + pd.DataFrame(_rng.normal(size=(30, 8)), index=_d, columns=_fa.columns)
_fa.iloc[0] = np.nan                                             # 整行缺失
_fa.iloc[5, 2] = np.nan; _fr.iloc[7, 4] = np.nan                 # 零星缺失
_ic = rank_ic(_fa, _fr)
assert isinstance(_ic, pd.Series) and len(_ic) == 30, "应返回长度 30 的 Series（每天一个值）"
for _i in [3, 5, 7, 20]:
    _m = _fa.iloc[_i].notna() & _fr.iloc[_i].notna()
    _ref = _fa.iloc[_i][_m].corr(_fr.iloc[_i][_m], method="spearman")
    assert np.isclose(_ic.iloc[_i], _ref), f"第 {_i} 天 RankIC 不对：{_ic.iloc[_i]} vs {_ref}（只用两边都非 NaN 的股票）"
assert np.isnan(_ic.iloc[0]), "整行缺失的日期应为 NaN"
print("✅ 全部检查通过")
