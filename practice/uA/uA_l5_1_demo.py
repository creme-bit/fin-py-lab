# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
