> 🎯 **本节目标**：理解 RAG（检索增强生成）的流程；手写文本分块（滑动窗口 + 重叠）和**基于字二元组的 TF-IDF 检索器**，并和 sklearn 的结果逐位对齐；认识关键词检索的局限，知道向量检索是下一步。

## 1. 理解：RAG 是什么？

大模型的知识停留在训练截止时，也不知道你手里那份年报写了什么，直接问还会**幻觉**（编一个看起来合理的数字）。RAG 的思路是“**开卷考试**”：

```
离线：文档 → 清洗 → 分块(chunk) → 建索引
在线：问题 → 检索最相关的 k 个块 → 把块和问题一起塞进 prompt → 大模型只根据资料回答并标注出处
```

本节做前半段（检索），下一节串起完整流程。

**分块（chunking）要点**
- 块太大：检索不精确、浪费 token；块太小：上下文被切断。
- 常用：按段落 / 句子切；或固定长度**滑动窗口 + 重叠**（overlap），防止关键信息正好被切在边界上。

**TF-IDF 检索（关键词检索的经典方法）**
- 中文不分词也能做：用**字二元组**（“不良贷款”→ 不良、良贷、贷款）当作词；
- `tf`：词在这个块里出现的次数；`idf = ln((1+N)/(1+df)) + 1`，N 是块数、df 是包含该词的块数——越常见的词权重越低；
- 每个块的向量 = tf × idf，再做 **L2 归一化**；问题也同样向量化；**余弦相似度 = 两个归一化向量的点积**。

```python demo
import re
import numpy as np

# —— 虚构的银行年报摘要，作为知识库 ——
KB = [
    "经营概况：2024年，星河银行实现营业收入1286.5亿元，同比增长4.2%；归属于母公司股东的净利润412.3亿元，同比增长6.1%。净息差为1.85%，较上年下降0.12个百分点，主要受贷款市场报价利率下调影响。",
    "资产质量：截至2024年末，不良贷款余额为215.7亿元，不良贷款率为1.08%，较年初下降0.04个百分点；拨备覆盖率为268.4%，较年初提高5.2个百分点。",
    "资本管理：核心一级资本充足率为10.86%，一级资本充足率为12.15%，资本充足率为15.02%，均满足监管要求。",
    "零售业务：零售客户数达到1.62亿户，个人存款余额2.35万亿元，同比增长9.8%。信用卡不良率上升至2.31%，本行已收紧信用卡授信政策。",
    "公司业务：绿色贷款余额3120亿元，同比增长28.5%；普惠小微贷款余额4560亿元，同比增长18.2%。",
    "金融科技：全年科技投入86.4亿元，占营业收入的6.7%；智能风控平台已覆盖全部零售信贷产品。",
    "风险提示：房地产行业风险仍需关注，对公房地产贷款不良率为3.65%，较年初上升0.42个百分点。",
    "利润分配：董事会建议每10股派发现金股利3.2元（含税），现金分红比例为30.1%。",
]

def tokenize(text):
    s = re.sub(r"[^\w]", "", text.lower())          # 去掉标点空格（\w 包含中文、字母、数字）
    return [s[i:i + 2] for i in range(len(s) - 1)]   # 字二元组

print("分词示例：", tokenize("不良贷款率是多少？"))

# —— 手写 TF-IDF ——
docs_tokens = [tokenize(d) for d in KB]
vocab = {t: i for i, t in enumerate(sorted({t for ts in docs_tokens for t in ts}))}
N = len(KB)
df = np.zeros(len(vocab))
for ts in docs_tokens:
    for t in set(ts):
        df[vocab[t]] += 1
idf = np.log((1 + N) / (1 + df)) + 1

def vectorize(tokens):
    v = np.zeros(len(vocab))
    for t in tokens:
        if t in vocab:                               # 词表外的词直接忽略
            v[vocab[t]] += 1
    v *= idf
    norm = np.linalg.norm(v)
    return v / norm if norm > 0 else v

M = np.vstack([vectorize(ts) for ts in docs_tokens])  # 每行一个块的向量
print(f"知识库 {N} 个块，词表大小 {len(vocab)}")

for q in ["不良贷款率是多少？", "科技投入占营收的比例", "房地产贷款风险", "坏账多不多"]:
    scores = M @ vectorize(tokenize(q))
    top = np.argsort(-scores)[:2]
    print(f"\n问：{q}")
    for i in top:
        print(f"  [{scores[i]:.3f}] {KB[i][:30]}…")

print("\n⚠️ “坏账多不多” 的得分全是 0：它和“不良贷款”意思一样，但没有共同的字——关键词检索的天花板。")
print("   解决：向量检索（embedding），用语义相似度代替字面匹配；实务中常把两者混合（hybrid search）。")

# —— 滑动窗口分块示例 ——
long_text = "".join(KB)
size, overlap = 80, 20
chunks = [long_text[i:i + size] for i in range(0, len(long_text), size - overlap)]
print(f"\n全文 {len(long_text)} 字 → 窗口 {size}、重叠 {overlap} → {len(chunks)} 块；相邻块共享 {overlap} 个字：")
print("  块1结尾：", chunks[0][-overlap:], "\n  块2开头：", chunks[1][:overlap])
```

```quiz
{"q": "RAG 主要解决大模型的什么问题？", "options": ["推理速度慢", "不了解私有 / 最新资料，容易编造事实（幻觉）", "不会写代码", "API 太贵"], "answer": 1, "explain": "通过检索把相关资料放进上下文，让模型“开卷作答”，并要求标注出处以便核查。"}
```

```quiz
{"q": "TF-IDF 中，一个在所有块里都出现的词（比如“本行”），它的 idf 会怎样？", "options": ["最大", "最小（接近 1，在这里的公式下）", "等于 0 并报错", "和普通词一样"], "answer": 1, "explain": "idf 衡量区分度：到处都有的词区分不了块，所以权重低。df=N 时 idf = ln(1)+1 = 1，是最小值。"}
```

```quiz
{"q": "分块时设置 overlap（重叠）的目的是？", "options": ["增加存储量", "防止一句关键的话被切在两个块的边界上而检索不到", "让块的数量变少", "提高 idf"], "answer": 1, "explain": "代价是存储和检索的冗余。常见设置是块长的 10%~20%。"}
```

## 2. 仿写：用 sklearn 对照，并尝试三元组

```python mimic
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

KB = [
    "资产质量：不良贷款率为1.08%，较年初下降0.04个百分点；拨备覆盖率为268.4%。",
    "零售业务：信用卡不良率上升至2.31%，本行已收紧信用卡授信政策。",
    "风险提示：对公房地产贷款不良率为3.65%，较年初上升0.42个百分点。",
    "利润分配：每10股派发现金股利3.2元（含税），现金分红比例为30.1%。",
]

# TODO 1：把 n 改成 3（字三元组），观察检索得分和排序的变化
n = 2
def tokenize(text):
    s = re.sub(r"[^\w]", "", text.lower())
    return [s[i:i + n] for i in range(len(s) - n + 1)]

vec = TfidfVectorizer(analyzer=tokenize)          # sklearn 允许传入自定义分词函数
X = vec.fit_transform(KB)

# TODO 2：换几个问题试试，比如 "信用卡风险怎么样"、"分红多少"
query = "房地产不良率"
scores = (X @ vec.transform([query]).T).toarray().ravel()
for i in np.argsort(-scores):
    print(f"[{scores[i]:.3f}] {KB[i][:24]}…")
```

## 3. 手写挑战

1. `chunk_text(text, size, overlap)`：滑动窗口分块。从 0 开始，每块 `text[start:start+size]`，步长 `size - overlap`；**当某一块已经覆盖到文本末尾时停止**（避免产生被前一块完全包含的尾巴）。`overlap >= size` 时 `raise ValueError`。
2. `TfidfRetriever`：`fit(docs)` 建索引（使用给定的 `tokenize`，idf 公式见上文，L2 归一化），`search(query, k=3)` 返回按得分从高到低排序的 `[(块下标, 得分), ...]`。

```python challenge
import re
import numpy as np

def tokenize(text):
    s = re.sub(r"[^\w]", "", text.lower())
    return [s[i:i + 2] for i in range(len(s) - 1)]

def chunk_text(text, size, overlap):
    pass

class TfidfRetriever:
    def fit(self, docs):
        # 你的代码：建立词表、计算 idf、构建归一化矩阵
        return self

    def search(self, query, k=3):
        pass
```

```python check
from sklearn.feature_extraction.text import TfidfVectorizer
_t = "abcdefghijklmnopqrstuvwxyz0123"          # 30 个字符
_ch = chunk_text(_t, 10, 3)
assert isinstance(_ch, list) and all(len(c) <= 10 for c in _ch), "每块长度不应超过 size"
assert _ch[0] == _t[:10] and _ch[1] == _t[7:17], "步长应为 size - overlap"
assert _ch[-1].endswith("3") and not _ch[-1] in _ch[-2], "最后一块应覆盖到末尾，且不应被前一块完全包含"
assert len(_ch) == 4, f"30 字、窗口 10、重叠 3 应得到 4 块，实际 {len(_ch)}"
assert chunk_text("abc", 10, 2) == ["abc"], "文本比窗口短时应只有一块"
try:
    chunk_text(_t, 5, 5); raise AssertionError("overlap >= size 时应 raise ValueError")
except ValueError:
    pass
_docs = ["不良贷款率为1.08%，较年初下降。", "信用卡不良率上升至2.31%。", "科技投入86.4亿元，占营业收入的6.7%。",
         "现金分红比例为30.1%。", "对公房地产贷款不良率为3.65%。"]
_r = TfidfRetriever().fit(_docs)
_res = _r.search("房地产贷款不良率", k=3)
assert isinstance(_res, list) and len(_res) == 3, "search 应返回 k 个结果"
assert _res[0][0] == 4, f"“房地产贷款不良率”应检索到第 4 号块，你的结果 {_res}"
assert all(_res[i][1] >= _res[i + 1][1] for i in range(len(_res) - 1)), "结果应按得分降序"
_v = TfidfVectorizer(analyzer=tokenize); _X = _v.fit_transform(_docs)
for _q in ["房地产贷款不良率", "科技投入占比", "分红"]:
    _ref = (_X @ _v.transform([_q]).T).toarray().ravel()
    for _i, _s in _r.search(_q, k=5):
        assert np.isclose(_s, _ref[_i]), f"问题“{_q}”块 {_i} 的得分 {_s:.4f} 与 sklearn {_ref[_i]:.4f} 不一致（检查 idf 公式与 L2 归一化）"
assert _r.search("天气怎么样", k=1)[0][1] == 0, "完全无关的问题得分应为 0"
print("✅ 全部检查通过：与 sklearn TfidfVectorizer 结果一致")
```

```python solution
import re
import numpy as np

def tokenize(text):
    s = re.sub(r"[^\w]", "", text.lower())
    return [s[i:i + 2] for i in range(len(s) - 1)]

def chunk_text(text, size, overlap):
    if overlap >= size:
        raise ValueError("overlap 必须小于 size")
    chunks, start = [], 0
    while True:
        chunks.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks

class TfidfRetriever:
    def fit(self, docs):
        self.docs = list(docs)
        toks = [tokenize(d) for d in self.docs]
        self.vocab = {t: i for i, t in enumerate(sorted({t for ts in toks for t in ts}))}
        df = np.zeros(len(self.vocab))
        for ts in toks:
            for t in set(ts):
                df[self.vocab[t]] += 1
        n = len(self.docs)
        self.idf = np.log((1 + n) / (1 + df)) + 1
        self.matrix = np.vstack([self._vec(ts) for ts in toks])
        return self

    def _vec(self, tokens):
        v = np.zeros(len(self.vocab))
        for t in tokens:
            if t in self.vocab:
                v[self.vocab[t]] += 1
        v *= self.idf
        norm = np.linalg.norm(v)
        return v / norm if norm > 0 else v

    def search(self, query, k=3):
        scores = self.matrix @ self._vec(tokenize(query))
        top = np.argsort(-scores, kind="stable")[:k]
        return [(int(i), float(scores[i])) for i in top]

r = TfidfRetriever().fit(["不良贷款率为1.08%", "现金分红比例为30.1%"])
print(r.search("分红比例", k=2), chunk_text("0123456789", 4, 1))
```

## 面试高频问答

- **Q：关键词检索（TF-IDF / BM25）和向量检索的区别？** —— 前者按字面匹配，精确、可解释、对专有名词和数字友好；后者按语义匹配，能处理同义改写（“坏账” ≈ “不良贷款”），但可能把相似但不同的数字/实体混淆。实务常用**混合检索 + 重排序（rerank）**。
- **Q：BM25 是什么？** —— TF-IDF 的改进：对词频做饱和（出现 10 次不比 5 次重要两倍），并按文档长度归一化。搜索引擎和 Elasticsearch 的默认算法。
- **Q：RAG 效果不好，从哪里排查？** —— 先看**检索**有没有找对块（召回率），再看生成。常见改进：调整分块策略、补充元数据过滤（年份、公司）、问题改写、混合检索、重排序。

> ✅ **下一步**：把检索结果交给大模型，生成带引用的答案，并用程序校验引用和数字——RAG 原型收官。
