> 🎯 **本节目标**：说清楚“为什么金融（风控 / 量化）这么爱用 GBDT 树模型”，并亲手把行情数据变成一张**没有泄露**的监督学习数据集：特征用过去，标签用未来。

## 1. 理解：为什么是树模型？

在表格型（tabular）金融数据上，LightGBM / XGBoost 几乎是默认选择。面试时能说出下面 5 点就很扎实：

1. **非线性 + 自动交叉**：“负债率高 **且** 收入低”才危险——线性模型要手工造交叉项，树天然会切分；
2. **不需要标准化**：树只看排序和切分点，对单调变换不敏感，量纲不同的特征直接用；
3. **原生处理缺失值**：LightGBM 会为缺失值学一个默认分裂方向（风控里“收入没填”本身就是信息）；
4. **对异常值相对稳健**：切分点只看顺序，极端值影响小；
5. **快 + 可解释**：训练快、可看特征重要性 / SHAP，便于向业务和监管解释。

缺点也要会说：容易过拟合小样本；外推能力差（没见过的取值范围只能输出叶子值）；金融时序信噪比极低，**模型再强也敌不过一个数据泄露**。

```python demo
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

# 风控小例子：① 负债率高 **且** 收入低才危险（交叉效应）② 年龄太小或太大都更危险（非单调）
rng = np.random.default_rng(0)
n = 4000
debt = rng.uniform(0, 1, n)
income = rng.lognormal(10, 0.5, n)
age = rng.integers(18, 70, n)
logit = -3 + 3 * ((debt > 0.6) & (income < 20000)) + 2 * ((age < 25) | (age > 60))
y = rng.uniform(size=n) < 1 / (1 + np.exp(-logit))
X = pd.DataFrame({"debt": debt, "income": income, "age": age})

tr, te = slice(0, 3000), slice(3000, None)          # 这里样本彼此独立，按顺序切即可
lr = LogisticRegression(max_iter=1000).fit(X[tr], y[tr])
gbm = HistGradientBoostingClassifier(max_iter=100, max_depth=3, random_state=0).fit(X[tr], y[tr])
print("违约率:", round(y.mean(), 3))
print("逻辑回归 AUC:", round(roc_auc_score(y[te], lr.predict_proba(X[te])[:, 1]), 3), " ← 学不到 U 型和交叉")
print("树模型   AUC:", round(roc_auc_score(y[te], gbm.predict_proba(X[te])[:, 1]), 3), " ← 自动学到了")
```

### 构造监督数据集：特征看过去，标签看未来

量化场景里最常见的设定：**在 t 日收盘后，用 t 及以前的数据，预测未来 h 天的收益方向**。

- 特征：`mom_20 = close / close.shift(20) - 1` 等（只用过去）
- 标签：`fwd_ret = close.shift(-h) / close - 1`（**只有标签**可以用负数 shift）
- 横截面选股常用“相对”标签：当天未来收益排名前 50% 记为 1，否则为 0——标签天然平衡，并剔除了大盘涨跌的影响。

⚠️ **坑**：最后 h 天没有未来收益，`fwd_ret` 是 NaN。如果直接写 `y = (fwd_ret > 0).astype(int)`，NaN > 0 结果是 `False`，这些行会被**悄悄当成 0**！必须先 `dropna` 再生成标签。

```python demo
import numpy as np
import pandas as pd

# —— 模拟 30 只股票 × 400 天，埋入一个弱信号：quality 高的股票未来收益略高 ——
rng = np.random.default_rng(1)
n_days, n_stocks = 400, 30
dates = pd.bdate_range("2022-01-03", periods=n_days)
codes = [f"S{i:02d}" for i in range(n_stocks)]
q = rng.normal(0, 1, n_stocks) + np.cumsum(rng.normal(0, 0.05, (n_days, n_stocks)), axis=0)
ret = np.zeros((n_days, n_stocks))
for t in range(1, n_days):
    ret[t] = 0.0008 * q[t - 1] - 0.08 * ret[t - 1] + rng.normal(0, 0.02, n_stocks)
close = pd.DataFrame(100 * np.exp(np.cumsum(ret, axis=0)), index=dates, columns=codes)
quality = pd.DataFrame(q + rng.normal(0, 0.5, q.shape), index=dates, columns=codes)  # 观测到的质量分带噪声

H = 5
feats = {
    "quality": quality,
    "mom_5": close / close.shift(5) - 1,
    "mom_20": close / close.shift(20) - 1,
    "vol_20": close.pct_change().rolling(20).std(),
}
fwd_ret = close.shift(-H) / close - 1                       # 标签用未来（只能用于 y）

# 宽表 → 长表：每行一个 (date, code)
data = pd.DataFrame({k: v.unstack() for k, v in feats.items()})
data["fwd_ret"] = fwd_ret.unstack()
data = data.swaplevel().sort_index()
data.index.names = ["date", "code"]
data = data.dropna()                                         # 先丢掉特征预热期 & 标签尾部的 NaN
data["y"] = (data.groupby(level="date")["fwd_ret"].rank(pct=True) > 0.5).astype(int)  # 横截面相对标签

print("数据集形状:", data.shape, "| 日期范围:", data.index.get_level_values(0).min().date(), "~",
      data.index.get_level_values(0).max().date())
print("最后一个可用日期应比行情最后一天早", H, "个交易日：", dates[-1].date(), "→", dates[-1 - H].date())
print("标签均值（应接近 0.5）:", round(data["y"].mean(), 3))
show(data.head(6))
```

```quiz
{"q": "为什么说树模型“不需要对特征做标准化”？", "options": ["因为树模型内部会自动标准化", "树只依据特征值的排序选择切分点，单调变换不改变切分结果", "因为金融数据本身已经标准化了", "这是错的，树模型必须标准化"], "answer": 1, "explain": "对特征做 log、z-score 等单调变换，排序不变，树的切分效果也不变。线性模型、神经网络、KNN 则对尺度敏感。"}
```

```quiz
{"q": "`fwd_ret = close.shift(-5) / close - 1` 之后直接写 `y = (fwd_ret > 0).astype(int)`，会出什么问题？", "options": ["没问题", "最后 5 行 fwd_ret 是 NaN，NaN > 0 为 False，被错误地标成 0", "会报错", "标签会全是 1"], "answer": 1, "explain": "这是一个非常隐蔽的 bug：模型会学到“最后几天总是跌”。正确顺序是先 dropna，再生成标签。"}
```

```quiz
{"q": "横截面选股时，标签为什么常用“当天收益排名前 50% 为 1”，而不是“收益 > 0 为 1”？", "options": ["计算更快", "剔除了大盘整体涨跌的影响，只学习股票间的相对强弱，且标签平衡", "因为收益不能为负", "监管要求"], "answer": 1, "explain": "大盘普涨时几乎所有股票收益都 > 0，模型学到的主要是择时而非选股。相对标签让模型专注于“选谁”。"}
```

## 2. 仿写：换一个预测周期和新特征

```python mimic
import numpy as np
import pandas as pd

rng = np.random.default_rng(2)
dates = pd.bdate_range("2022-01-03", periods=300)
close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0.0002, 0.015, len(dates)))), index=dates)

# TODO 1：把预测周期 H 改成 10
H = 5
# TODO 2：新增特征 "ma_gap" = close / close.rolling(10).mean() - 1
df = pd.DataFrame({
    "mom_5": close / close.shift(5) - 1,
    "vol_20": close.pct_change().rolling(20).std(),
})
df["fwd_ret"] = close.shift(-H) / close - 1
df = df.dropna()
df["y"] = (df["fwd_ret"] > 0).astype(int)

print("样本数:", len(df), "| 最后一个样本日期:", df.index[-1].date(), "| 行情最后一天:", dates[-1].date())
print("各特征与未来收益的相关系数：")
print(df.drop(columns="y").corr()["fwd_ret"].drop("fwd_ret").round(3))
```

## 3. 手写挑战

实现 `make_dataset(close, horizon=5)`，输入单只股票的收盘价 Series，返回 DataFrame：

- 特征列：`mom_5`、`mom_20`（`close/close.shift(n)-1`）、`vol_20`（日收益的 20 日滚动标准差，不年化）
- 标签列：`y`，未来 `horizon` 天收益 > 0 为 1，否则 0，类型为 int
- **不保留 fwd_ret 列**；任何含 NaN 的行都要去掉（包括特征预热期和标签尾部）
- 列顺序：`["mom_5", "mom_20", "vol_20", "y"]`

```python challenge
import numpy as np
import pandas as pd

def make_dataset(close, horizon=5):
    pass
```

```python check
_rng = np.random.default_rng(3)
_d = pd.bdate_range("2023-01-02", periods=150)
_c = pd.Series(10 * np.exp(np.cumsum(_rng.normal(0, 0.02, 150))), index=_d)
_ds = make_dataset(_c, horizon=5)
assert isinstance(_ds, pd.DataFrame), "应返回 DataFrame"
assert list(_ds.columns) == ["mom_5", "mom_20", "vol_20", "y"], f"列名/顺序不对：{list(_ds.columns)}"
assert not _ds.isna().any().any(), "不应含 NaN"
assert _ds.index[0] == _d[20], "第一个样本应是第 21 个交易日（mom_20 / vol_20 预热 20 天）"
assert _ds.index[-1] == _d[-6], "最后一个样本应是倒数第 6 天——最后 5 天没有未来收益，必须删除而不是标成 0"
_t = _d[60]
assert _ds.loc[_t, "y"] == int(_c.iloc[65] / _c.iloc[60] - 1 > 0), "标签计算不对"
assert np.isclose(_ds.loc[_t, "mom_20"], _c.iloc[60] / _c.iloc[40] - 1), "mom_20 计算不对"
assert _ds["y"].dtype.kind == "i", "y 应为 int 类型"
assert len(make_dataset(_c, horizon=10)) == len(_ds) - 5, "horizon 参数没有生效"
print("✅ 全部检查通过")
```

```python solution
import numpy as np
import pandas as pd

def make_dataset(close, horizon=5):
    df = pd.DataFrame({
        "mom_5": close / close.shift(5) - 1,
        "mom_20": close / close.shift(20) - 1,
        "vol_20": close.pct_change().rolling(20).std(),
    })
    fwd_ret = close.shift(-horizon) / close - 1
    df = df[fwd_ret.notna()].dropna()          # 先删掉没有标签的尾部，再删特征预热期
    df["y"] = (fwd_ret.loc[df.index] > 0).astype(int)
    return df

_c = pd.Series(np.linspace(10, 12, 60), index=pd.bdate_range("2023-01-02", periods=60))
print(make_dataset(_c).tail(3))
```

## 面试高频问答

- **Q：为什么 GBDT 在表格数据上通常胜过神经网络？** —— 表格特征异质、含缺失与离散变量，样本量中等；树模型归纳偏置更合适、调参成本低。神经网络在文本 / 序列 / 海量数据上更有优势。
- **Q：LightGBM 和 XGBoost 的区别？** —— LightGBM 用直方图 + **leaf-wise**（按叶子生长，同样叶子数下更深、更快但更易过拟合）+ GOSS / EFB 加速；XGBoost 默认 **level-wise** 生长，更稳。两者效果通常相近。
- **Q：标签怎么定义？** —— 回归（未来收益）、二分类（涨跌 / 前 50%）、排序（LambdaRank）。金融信噪比低，分类和排序往往比直接回归收益更稳。

> ✅ **下一步**：数据集有了，怎么切训练 / 测试？随机切分会让你的模型“看起来很准”——下一节揭穿它。
