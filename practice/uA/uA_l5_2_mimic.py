# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
