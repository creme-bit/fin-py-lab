# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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


# ===== 自动检查：写完上面的函数后直接运行本文件 =====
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
