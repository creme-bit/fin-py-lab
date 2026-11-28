# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

def train_valid_auc(params, X_tr, y_tr, X_va, y_va):
    pass

def probe_select(X, y, n_probes=5, seed=0):
    pass


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
_rng = np.random.default_rng(11)
_n = 5000
_X = pd.DataFrame(_rng.normal(size=(_n, 6)), columns=["sig_a", "sig_b", "n1", "n2", "n3", "n4"])
_y = (_rng.uniform(size=_n) < 1 / (1 + np.exp(-(0.8 * _X.sig_a - 0.6 * _X.sig_b)))).astype(int)
_r = train_valid_auc(dict(n_estimators=100, num_leaves=7, verbosity=-1, random_state=0), _X[:3500], _y[:3500], _X[3500:], _y[3500:])
assert isinstance(_r, tuple) and len(_r) == 2, "train_valid_auc 应返回 (train_auc, valid_auc)"
assert 0.6 < _r[1] < _r[0] < 1, f"AUC 数值不合理：{_r}"
_deep = train_valid_auc(dict(n_estimators=300, num_leaves=127, min_child_samples=2, verbosity=-1, random_state=0), _X[:3500], _y[:3500], _X[3500:], _y[3500:])
assert (_deep[0] - _deep[1]) > (_r[0] - _r[1]), "复杂模型的训练-验证差距应更大"
_sel = probe_select(_X, _y, n_probes=5, seed=0)
assert isinstance(_sel, list), "probe_select 应返回 list"
assert not any(str(c).startswith("probe") for c in _sel), "返回结果不应包含探针列"
assert set(_sel) <= set(_X.columns), "返回的应是原始特征名"
assert _sel[:2] == ["sig_a", "sig_b"], f"两个有效特征应排在最前（按重要性降序），你的结果：{_sel}"
assert "probe_0" not in _X.columns, "不要修改传入的 X（先 copy）"
print("✅ 全部检查通过，选出的特征：", _sel)
