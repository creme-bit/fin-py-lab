> 🎯 **本节目标**：完成一个完整的风控违约预测小项目：模拟贷款申请数据 → **跨时间（OOT）验证** → 逻辑回归基线 vs LightGBM → AUC / KS → 手写业务最常看的 **Lift 分箱表**，并能说出“通过率 vs 坏账率”的业务含义。

## 1. 理解：风控建模的标准流程

1. **样本**：每行一笔贷款申请，特征是**申请时点**可知的信息（年龄、收入、负债率、近 6 个月逾期次数、近 3 个月征信查询次数……），标签是**之后**一段表现期内是否违约（如逾期 30 天以上）。
2. **切分**：按**申请时间**切成训练 / 验证 / **OOT（Out-of-Time）**。OOT 是最后几个月的数据，模拟“模型上线后遇到的新客群”。风控评审最看重 OOT 表现。
3. **基线**：逻辑回归（评分卡的底层模型，可解释、监管友好），需要填补缺失 + 标准化；
4. **挑战者**：LightGBM，原生处理缺失，自动学非线性；
5. **评估**：AUC、KS，以及 **Lift 分箱表**——把客户按分数从高风险到低风险分成 10 组，看每组坏账率。业务方据此决定**拒绝哪些人**。

> 💡 **缺失本身是信息**：申请人不填收入，往往风险更高。LightGBM 能直接利用这一点；逻辑回归用中位数填补后就丢掉了这个信号（可以手动加一列 `income_missing` 指示变量）。

```python demo
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, roc_curve

def make_loans(n=8000, seed=2024):
    """模拟 2023 年全年的贷款申请。违约逻辑是人为设定的“真相”，用来检验模型能否学到。"""
    rng = np.random.default_rng(seed)
    month = rng.integers(1, 13, n)
    apply_date = pd.Timestamp("2023-01-01") + pd.to_timedelta((month - 1) * 30 + rng.integers(0, 28, n), unit="D")
    age = rng.integers(18, 66, n)
    income = rng.lognormal(np.log(8000), 0.5, n)
    debt_ratio = np.clip(rng.beta(2, 4, n) * 1.3, 0, 1.2)
    credit_months = (np.maximum(age - 18, 0) * 12 * rng.uniform(0.2, 1, n)).astype(int)
    n_overdue = rng.poisson(0.3, n)
    n_inquiry = rng.poisson(1.5, n)
    loan_amt = np.round(rng.lognormal(np.log(30000), 0.6, n), -2)
    income_missing = rng.uniform(size=n) < 0.12
    logit = (-4.2 + 1.0 * n_overdue + 0.3 * n_inquiry + 4.0 * np.maximum(debt_ratio - 0.5, 0)
             - 0.8 * (np.log(income) - np.log(8000)) + 1.0 * ((age < 23) | (age > 58))
             - 0.006 * np.minimum(credit_months, 120) + 0.9 * income_missing + 0.3 * (month >= 10))
    y = (rng.uniform(size=n) < 1 / (1 + np.exp(-logit))).astype(int)
    income = np.where(income_missing, np.nan, np.round(income, -1))
    df = pd.DataFrame({"apply_date": apply_date, "age": age, "income": income, "debt_ratio": debt_ratio.round(3),
                       "credit_months": credit_months, "n_overdue_6m": n_overdue, "n_inquiry_3m": n_inquiry,
                       "loan_amt": loan_amt, "default": y})
    return df.sort_values("apply_date").reset_index(drop=True)

df = make_loans()
FEATS = ["age", "income", "debt_ratio", "credit_months", "n_overdue_6m", "n_inquiry_3m", "loan_amt"]
print(f"样本 {len(df)} 笔，整体违约率 {df['default'].mean():.2%}，收入缺失率 {df['income'].isna().mean():.1%}")
print("收入缺失 vs 未缺失 的违约率：",
      f"{df.loc[df.income.isna(), 'default'].mean():.2%} vs {df.loc[df.income.notna(), 'default'].mean():.2%}")

# —— 按申请月份切分：1-8 月训练，9-10 月验证，11-12 月 OOT ——
m = df["apply_date"].dt.month
seg = {"train": m <= 8, "valid": (m >= 9) & (m <= 10), "OOT": m >= 11}
X, y = df[FEATS], df["default"]

lr = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000))
lr.fit(X[seg["train"]], y[seg["train"]])
gbm = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=7, min_child_samples=80,
                         subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbosity=-1, random_state=0)
gbm.fit(X[seg["train"]], y[seg["train"]])

def ks(y_true, s):
    fpr, tpr, _ = roc_curve(y_true, s)
    return np.max(tpr - fpr)

rows = []
for name, model in [("逻辑回归", lr), ("LightGBM", gbm)]:
    for s_name in ["valid", "OOT"]:
        p = model.predict_proba(X[seg[s_name]])[:, 1]
        rows.append({"模型": name, "数据段": s_name, "AUC": roc_auc_score(y[seg[s_name]], p), "KS": ks(y[seg[s_name]], p)})
show(pd.DataFrame(rows).set_index(["模型", "数据段"]))

# —— 业务视角：如果只批准风险最低的 X% 客户，批准客群的坏账率是多少？——
oot = df[seg["OOT"]].copy()
oot["score"] = gbm.predict_proba(oot[FEATS])[:, 1]
oot = oot.sort_values("score")                       # 风险从低到高
for approve in [0.5, 0.7, 0.9, 1.0]:
    k = int(len(oot) * approve)
    print(f"通过率 {approve:.0%} → 坏账率 {oot['default'].iloc[:k].mean():.2%}")
```

```quiz
{"q": "风控模型评审时，为什么特别看重 OOT（跨时间样本外）表现？", "options": ["OOT 样本量最大", "模型上线后面对的是未来的新客群，OOT 最接近真实上线效果，能暴露客群漂移问题", "OOT 数据最干净", "因为监管只要求 OOT"], "answer": 1, "explain": "随机切出的测试集和训练集来自同一时期，会高估效果。上面的模拟里 10 月后客群变差，OOT 就能体现。"}
```

```quiz
{"q": "逻辑回归建模时，为什么要先 SimpleImputer 再 StandardScaler？而 LightGBM 不需要？", "options": ["逻辑回归不接受 NaN，且对特征尺度敏感；树模型原生支持缺失、对尺度不敏感", "两者都需要，只是 LightGBM 内部做了", "LightGBM 也需要，否则会报错", "这是为了加速训练"], "answer": 0, "explain": "这也是面试中“为什么风控爱用 GBDT”的工程角度答案：预处理更少，缺失信息被保留。"}
```

```quiz
{"q": "Lift 表中，第 1 组（分数最高的 10%）的 lift = 3.2，含义是？", "options": ["这组有 3.2% 的人违约", "这组的违约率是整体平均违约率的 3.2 倍", "模型 AUC 为 0.32", "这组样本量是平均的 3.2 倍"], "answer": 1, "explain": "lift = 组内坏账率 / 整体坏账率。头部 lift 越高、且各组坏账率单调递减，说明模型排序能力越好。"}
```

## 2. 仿写：给逻辑回归加上缺失指示变量

```python mimic
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

# 简化版数据：收入缺失的人风险更高
rng = np.random.default_rng(5)
n = 6000
income = rng.lognormal(np.log(8000), 0.5, n)
missing = rng.uniform(size=n) < 0.15
debt = rng.uniform(0, 1, n)
logit = -3 + 2.5 * debt - 0.8 * (np.log(income) - np.log(8000)) + 1.2 * missing
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-logit))).astype(int)
X = pd.DataFrame({"income": np.where(missing, np.nan, income), "debt": debt})

# TODO 1：新增一列 X["income_missing"] = X["income"].isna().astype(int)
# TODO 2：新增一列 X["log_income"] = np.log(X["income"])，并把原始 income 列删掉

tr, te = slice(0, 4000), slice(4000, None)
model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=1000))
model.fit(X[tr], y[tr])
print("特征:", list(X.columns))
print("测试 AUC:", round(roc_auc_score(y[te], model.predict_proba(X[te])[:, 1]), 4))
```

## 3. 手写挑战

实现 `lift_table(y, score, n_bins=10)`，返回 DataFrame：

- 分箱：`pd.qcut(score.rank(method="first"), n_bins, labels=False)` 得到 0~n_bins-1（0 = 分数最低），再翻转成 **`bin = n_bins - qcut结果`**，即 **1 = 分数最高（风险最高）**；
- 索引名为 `bin`，取值 1..n_bins 升序；
- 列（按顺序）：`n`（样本数）、`n_bad`（违约数）、`bad_rate`、`lift`（= bad_rate / 整体违约率）、`cum_bad_pct`（从第 1 组开始累计抓到的违约占全部违约的比例）。

```python challenge
import numpy as np
import pandas as pd

def lift_table(y, score, n_bins=10):
    pass
```

```python check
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
```

```python solution
import numpy as np
import pandas as pd

def lift_table(y, score, n_bins=10):
    df = pd.DataFrame({"y": np.asarray(y), "score": np.asarray(score)})
    df["bin"] = n_bins - pd.qcut(df["score"].rank(method="first"), n_bins, labels=False)
    t = df.groupby("bin").agg(n=("y", "size"), n_bad=("y", "sum")).sort_index()
    t["bad_rate"] = t["n_bad"] / t["n"]
    t["lift"] = t["bad_rate"] / df["y"].mean()
    t["cum_bad_pct"] = t["n_bad"].cumsum() / t["n_bad"].sum()
    return t

_rng = np.random.default_rng(0)
_y = (_rng.uniform(size=1000) < 0.1).astype(int)
print(lift_table(_y, _rng.normal(size=1000) + _y, n_bins=5).round(3))
```

## 面试高频问答

- **Q：介绍一个你做过的风控模型项目。** —— 用 STAR 结构讲：数据（样本、表现期、标签定义）→ 切分（OOT）→ 特征（缺失处理、分箱）→ 模型（LR 基线 vs GBDT）→ 指标（AUC/KS/Lift，OOT 是否稳定）→ 业务效果（同通过率下坏账率下降多少）。这节课就是一个可讲的小样。
- **Q：什么是 PSI？** —— 群体稳定性指数，衡量特征或分数分布在两个时期之间的漂移：`Σ (实际占比 − 预期占比) × ln(实际占比 / 预期占比)`。< 0.1 稳定，> 0.25 需要关注。
- **Q：样本不平衡怎么处理？** —— 先用对不平衡不敏感的指标（AUC/KS）；需要时用 `scale_pos_weight` / class_weight 调整权重；谨慎使用过采样（SMOTE 可能引入噪声，且只能在训练集上做）。

> 🎉 **单元 A 完成！** 你已经能独立搭建“无泄露数据集 → 时序切分 → 训练 → 手写指标评估”的完整流程。下一站：单元 B，把预测信号变成真正的策略收益。
