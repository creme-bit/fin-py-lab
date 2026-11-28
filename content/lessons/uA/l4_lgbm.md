> 🎯 **本节目标**：用时序切分 + early stopping 训练 LightGBM；学会读特征重要性并识别其中的陷阱；用“训练 AUC vs 验证 AUC”诊断过拟合；手写**随机探针（probe）特征筛选**。

## 1. 理解：一个规范的训练流程

```
数据集 ──按日期──> [训练 60%] gap [验证 20%] gap [测试 20%]
                     │            │              │
                   fit 模型     early stopping   最后只看一次
                               + 调参
```

**LightGBM 关键参数（够实习生用的最小集合）**

| 参数 | 作用 | 金融数据常用取值 |
|---|---|---|
| `learning_rate` | 每棵树的步长 | 0.01~0.05（小一点 + 更多树） |
| `num_leaves` | 每棵树的叶子数，**复杂度主旋钮** | 7~31（金融信噪比低，别太大） |
| `min_child_samples` | 叶子最少样本数，**防过拟合主旋钮** | 50~500 |
| `subsample` / `colsample_bytree` | 行 / 列采样 | 0.6~0.9 |
| `n_estimators` + early stopping | 树的数量 | 让验证集来决定 |

**特征重要性两种口径**：`split`（被用来分裂的次数）和 `gain`（分裂带来的损失下降总和）。`gain` 更可靠，但两者都有坑：
- 在**低信噪比**数据上，纯噪声特征也能拿到不低的重要性（模型在拟合噪声）；
- 高相关的特征会“瓜分”重要性。
- 实用技巧：加入几列**随机噪声探针（probe）**，重要性不如探针的特征，可以认为没用。

```python demo
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

# —— 面板数据（与 A-1 相同的生成方式，信号稍强）+ 3 列纯噪声特征 ——
rng = np.random.default_rng(1)
n_days, n_stocks, H = 500, 40, 5
dates = pd.bdate_range("2021-01-04", periods=n_days)
codes = [f"S{i:02d}" for i in range(n_stocks)]
q = rng.normal(0, 1, n_stocks) + np.cumsum(rng.normal(0, 0.05, (n_days, n_stocks)), axis=0)
ret = np.zeros((n_days, n_stocks))
for t in range(1, n_days):
    ret[t] = 0.0015 * q[t - 1] - 0.08 * ret[t - 1] + rng.normal(0, 0.02, n_stocks)
close = pd.DataFrame(100 * np.exp(np.cumsum(ret, axis=0)), index=dates, columns=codes)
feats = {
    "quality": pd.DataFrame(q + rng.normal(0, 0.5, q.shape), index=dates, columns=codes),
    "rev_1": close.pct_change(),
    "mom_5": close / close.shift(5) - 1,
    "mom_20": close / close.shift(20) - 1,
    "vol_20": close.pct_change().rolling(20).std(),
}
for i in range(3):
    feats[f"noise_{i}"] = pd.DataFrame(rng.normal(size=close.shape), index=dates, columns=codes)
data = pd.DataFrame({k: v.unstack() for k, v in feats.items()})
data["fwd"] = (close.shift(-H) / close - 1).unstack()
data = data.swaplevel().sort_index().dropna()
data["y"] = (data.groupby(level=0)["fwd"].rank(pct=True) > 0.5).astype(int)

# —— 按日期切分：训练 / 验证 / 测试，每段之间留 H 天 gap ——
d = data.index.get_level_values(0)
ud = d.unique()
c1, c2 = int(len(ud) * 0.6), int(len(ud) * 0.8)
i_tr = d < ud[c1 - H]
i_va = (d >= ud[c1]) & (d < ud[c2 - H])
i_te = d >= ud[c2]
X, y = data.drop(columns=["fwd", "y"]), data["y"]
print("训练/验证/测试 样本数:", i_tr.sum(), i_va.sum(), i_te.sum())

# —— 原生 API 训练 + early stopping（各版本 LightGBM 都稳定）——
params = dict(objective="binary", metric="auc", learning_rate=0.03, num_leaves=15, min_child_samples=100,
              subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbosity=-1, seed=0)
dtr = lgb.Dataset(X[i_tr], y[i_tr])
dva = lgb.Dataset(X[i_va], y[i_va], reference=dtr)
booster = lgb.train(params, dtr, num_boost_round=500, valid_sets=[dva],
                    callbacks=[lgb.early_stopping(50, verbose=False)])
print("early stopping 选出的树数量:", booster.best_iteration)
for name, idx in [("训练", i_tr), ("验证", i_va), ("测试", i_te)]:
    print(f"{name} AUC = {roc_auc_score(y[idx], booster.predict(X[idx], num_iteration=booster.best_iteration)):.4f}")

imp = pd.DataFrame({
    "gain": booster.feature_importance("gain"),
    "split": booster.feature_importance("split"),
}, index=X.columns).sort_values("gain", ascending=False)
imp["gain_pct"] = imp["gain"] / imp["gain"].sum()
show(imp)

import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(6, 3))
colors = ["#e45756" if c.startswith("noise") else "#4c78a8" for c in imp.index]
ax.barh(imp.index[::-1], imp["gain_pct"][::-1], color=colors[::-1])
ax.set_title("Feature importance (gain share)   red = pure noise")
plt.tight_layout()
```

注意看：噪声特征的重要性并不是 0，甚至可能超过部分真实特征——这就是金融数据“低信噪比”的直观体现。

### 过拟合诊断：训练 AUC 和验证 AUC 的差距

```python demo
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

# 简化数据：2 个有效特征 + 6 个噪声特征，信号很弱（模拟金融场景）
rng = np.random.default_rng(0)
n = 6000
X = pd.DataFrame(rng.normal(size=(n, 8)), columns=[f"f{i}" for i in range(8)])
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.3 * X.f0 - 0.2 * X.f1)))).astype(int)
X_tr, y_tr, X_va, y_va = X[:4000], y[:4000], X[4000:], y[4000:]

rows = []
for num_leaves in [3, 7, 31, 127]:
    m = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=num_leaves,
                           min_child_samples=5, verbosity=-1, random_state=0).fit(X_tr, y_tr)
    auc_tr = roc_auc_score(y_tr, m.predict_proba(X_tr)[:, 1])
    auc_va = roc_auc_score(y_va, m.predict_proba(X_va)[:, 1])
    rows.append({"num_leaves": num_leaves, "train_auc": auc_tr, "valid_auc": auc_va, "gap": auc_tr - auc_va})
show(pd.DataFrame(rows).set_index("num_leaves"))
print("规律：模型越复杂 → 训练 AUC 越接近 1，验证 AUC 反而下降 → 过拟合")
```

```quiz
{"q": "训练 AUC = 0.98，验证 AUC = 0.52。最合理的下一步是？", "options": ["增加 num_leaves", "减小 min_child_samples", "降低模型复杂度（减小 num_leaves、增大 min_child_samples、加采样），并检查是否有泄露", "直接上线"], "answer": 2, "explain": "巨大的训练-验证差距是典型过拟合。金融数据信噪比低，正则化要比普通机器学习任务更强。"}
```

```quiz
{"q": "early stopping 用哪部分数据来决定“停在第几棵树”？", "options": ["训练集", "验证集", "测试集", "全部数据"], "answer": 1, "explain": "用验证集监控指标。注意：这样验证集也被“用过”了，所以还需要一个完全不碰的测试集给出最终无偏估计。"}
```

```quiz
{"q": "在特征里加入几列随机噪声“探针”，目的是什么？", "options": ["提高模型准确率", "作为重要性的基准线：重要性还不如随机噪声的特征，大概率没有真实信息", "增加特征数量让模型更复杂", "防止 early stopping"], "answer": 1, "explain": "这是简单好用的特征筛选方法，思想与 Boruta / Null Importance 类似。"}
```

## 2. 仿写：调参观察过拟合

```python mimic
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

rng = np.random.default_rng(3)
n = 5000
X = pd.DataFrame(rng.normal(size=(n, 6)), columns=[f"f{i}" for i in range(6)])
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.4 * X.f0 + 0.3 * X.f1 * X.f2)))).astype(int)
X_tr, y_tr, X_va, y_va = X[:3500], y[:3500], X[3500:], y[3500:]

# TODO 1：把 min_child_samples 从 5 改成 200，观察 gap 的变化
# TODO 2：再加上 subsample=0.7, subsample_freq=1, colsample_bytree=0.7 试试
params = dict(n_estimators=300, learning_rate=0.05, num_leaves=31, min_child_samples=5, verbosity=-1, random_state=0)

m = lgb.LGBMClassifier(**params).fit(X_tr, y_tr)
tr = roc_auc_score(y_tr, m.predict_proba(X_tr)[:, 1])
va = roc_auc_score(y_va, m.predict_proba(X_va)[:, 1])
print(f"train AUC={tr:.3f}  valid AUC={va:.3f}  gap={tr - va:.3f}")
```

## 3. 手写挑战

1. `train_valid_auc(params, X_tr, y_tr, X_va, y_va)`：用 `lgb.LGBMClassifier(**params)` 训练，返回 `(train_auc, valid_auc)` 两个 float。
2. `probe_select(X, y, n_probes=5, seed=0)`：
   - 复制 X，加入 `n_probes` 列标准正态随机数，列名 `probe_0`、`probe_1`……（用 `np.random.default_rng(seed)`）；
   - 用 `lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=15, min_child_samples=50, importance_type="gain", verbosity=-1, random_state=0)` 训练；
   - 返回**原始特征**中 gain 重要性 **大于所有探针最大值** 的特征名列表，按重要性从高到低排序。

```python challenge
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

def train_valid_auc(params, X_tr, y_tr, X_va, y_va):
    pass

def probe_select(X, y, n_probes=5, seed=0):
    pass
```

```python check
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
```

```python solution
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score

def train_valid_auc(params, X_tr, y_tr, X_va, y_va):
    m = lgb.LGBMClassifier(**params).fit(X_tr, y_tr)
    tr = roc_auc_score(y_tr, m.predict_proba(X_tr)[:, 1])
    va = roc_auc_score(y_va, m.predict_proba(X_va)[:, 1])
    return float(tr), float(va)

def probe_select(X, y, n_probes=5, seed=0):
    rng = np.random.default_rng(seed)
    Xp = X.copy()
    probes = [f"probe_{i}" for i in range(n_probes)]
    for p in probes:
        Xp[p] = rng.normal(size=len(Xp))
    m = lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=15, min_child_samples=50,
                           importance_type="gain", verbosity=-1, random_state=0).fit(Xp, y)
    imp = pd.Series(m.feature_importances_, index=Xp.columns)
    threshold = imp[probes].max()
    real = imp.drop(probes)
    return real[real > threshold].sort_values(ascending=False).index.tolist()

_rng = np.random.default_rng(0)
_X = pd.DataFrame(_rng.normal(size=(2000, 4)), columns=["a", "b", "c", "d"])
_y = (_X.a + 0.3 * _rng.normal(size=2000) > 0).astype(int)
print(probe_select(_X, _y))
```

## 面试高频问答

- **Q：LightGBM 怎么防止过拟合？** —— 降复杂度（`num_leaves`、`max_depth`）、增大 `min_child_samples`、行列采样、L1/L2 正则（`reg_alpha` / `reg_lambda`）、小学习率 + early stopping；以及**最重要的**：用时序验证而不是随机验证来判断。
- **Q：特征重要性可靠吗？** —— 有偏：偏向高基数 / 连续特征，相关特征会分摊。更可靠的有 **permutation importance**（在验证集上打乱某列看指标下降多少）和 **SHAP**。
- **Q：模型上线后效果衰减怎么办？** —— 监控特征分布漂移（PSI）、滚动重训、用滚动窗口训练、降低对单一特征的依赖。

> ✅ **下一步**：把本单元所有知识串起来，完成一个风控违约预测小项目。
