# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

import numpy as np

def walk_forward_splits(n, n_splits, test_size, gap=0, max_train_size=None):
    splits = []
    # 你的代码
    return splits


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
from sklearn.model_selection import TimeSeriesSplit
for _args in [(100, 4, 10, 0, None), (100, 4, 10, 5, None), (250, 5, 20, 20, 60), (57, 3, 7, 2, 15)]:
    _n, _k, _ts, _gap, _mx = _args
    _mine = walk_forward_splits(_n, _k, _ts, gap=_gap, max_train_size=_mx)
    _ref = list(TimeSeriesSplit(n_splits=_k, test_size=_ts, gap=_gap, max_train_size=_mx).split(np.arange(_n)))
    assert isinstance(_mine, list) and len(_mine) == _k, f"{_args}: 应返回 {_k} 个 fold"
    for (_a, _b), (_ra, _rb) in zip(_mine, _ref):
        assert np.array_equal(np.asarray(_a), _ra), f"{_args}: 训练集索引不一致，期望 {_ra[0]}~{_ra[-1]}，你的是 {_a[0]}~{_a[-1]}"
        assert np.array_equal(np.asarray(_b), _rb), f"{_args}: 测试集索引不一致"
        assert max(_a) < min(_b) - _gap, "训练集必须在测试集之前并留出 gap"
print("✅ 全部检查通过：和 sklearn TimeSeriesSplit 完全一致")
