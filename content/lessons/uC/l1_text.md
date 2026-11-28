> 🎯 **本节目标**：把杂乱的财经新闻 / 公告文本清洗干净（HTML、全角半角、免责声明、空白、去重），用正则抽取“同比增长/下降 x%”这类关键指标，并做一个关键词情绪基线——为下一节用大模型做对比。

> ⚠️ 本单元所有新闻、公司、数字均为**虚构示例**，仅用于练习。

## 1. 理解：为什么大模型时代还要文本清洗？

- **省钱**：API 按 token 计费，HTML 标签、免责声明、重复段落都是白花钱；
- **提质**：噪声会干扰模型判断，也会污染 RAG 检索（下一节）；
- **可控**：确定性的指标（数字、百分比）用正则抽取更可靠、可审计，大模型更适合做理解和归纳。

**常用清洗步骤**

| 步骤 | 工具 | 例子 |
|---|---|---|
| HTML 实体与标签 | `html.unescape` + `re.sub(r"<[^>]+>", "", s)` | `&nbsp;`、`<p>` |
| 全角 → 半角 | `unicodedata.normalize("NFKC", s)` | `１２．５％` → `12.5%` |
| 去模板文字 | 正则删除 | “免责声明：……” |
| 空白规整 | `re.sub(r"\s+", " ", s).strip()` | 多余换行、制表符 |
| 去重 | 规范化后求集合 / 哈希 | 多家媒体转载同一篇 |

**正则速记**：`\d+(?:\.\d+)?` 匹配整数或小数；`(?:...)` 是不捕获的分组；`.*?` 是非贪婪匹配；`[^。]` 匹配除句号外的任意字符。

```python demo
import re
import html
import unicodedata

raw_news = [
    "<p>【星河科技】公司公告：2024年营业收入同比增长１２．５％，净利润同比增长８．３％。</p>免责声明：本文仅供参考，不构成投资建议。",
    "<div>星河科技&nbsp;2024年营业收入同比增长12.5%，净利润同比增长8.3%。</div>",
    "蓝海银行 三季度   不良贷款率较年初下降0.05个百分点，\n 归母净利润同比下降3.2%，拨备覆盖率保持稳定。",
    "<b>远航物流</b>受需求疲软影响，营收同比减少15%，公司下调全年业绩指引，股价大跌。",
]

def clean_text(s):
    s = html.unescape(s)                         # &nbsp; → 空格
    s = re.sub(r"<[^>]+>", "", s)                # 去 HTML 标签
    s = unicodedata.normalize("NFKC", s)         # 全角数字/字母/符号 → 半角
    s = re.sub(r"免责声明[:：].*$", "", s, flags=re.S)   # 去掉免责声明及其后内容
    s = re.sub(r"\s+", " ", s).strip()           # 空白规整
    return s

cleaned = [clean_text(s) for s in raw_news]
for s in cleaned:
    print("•", s)

# 去重：去掉标点和空格后比较（转载稿常只差几个符号）
def norm_key(s):
    return re.sub(r"[\W_]+", "", s)
seen, unique = set(), []
for s in cleaned:
    k = norm_key(s.replace("【星河科技】公司公告:", "星河科技"))   # 演示用：去掉来源前缀再比较
    if k not in seen:
        seen.add(k); unique.append(s)
print(f"\n去重前 {len(cleaned)} 条 → 去重后 {len(unique)} 条")

# 抽取 “指标 + 同比 + 方向 + 百分比”
pattern = re.compile(r"(营业收入|营收|净利润|归母净利润)[^。；]*?同比(增长|上升|下降|减少)(\d+(?:\.\d+)?)%")
for s in unique:
    for metric, direction, pct in pattern.findall(s):
        val = float(pct) * (1 if direction in ("增长", "上升") else -1)
        print(f"  {metric:<6} {val:+.1f}%   ← {s[:16]}…")

# 关键词情绪基线：数正面词和负面词
POS = ["增长", "上升", "超预期", "稳定", "上调"]
NEG = ["下降", "减少", "疲软", "下调", "大跌", "亏损"]
for s in unique:
    score = sum(s.count(w) for w in POS) - sum(s.count(w) for w in NEG)
    print(f"情绪分 {score:+d} | {s[:28]}…")
print("\n问题：“不良贷款率下降”其实是好事，但关键词法把它算成了负面 → 这就是下一节要用大模型的原因")
```

```quiz
{"q": "`unicodedata.normalize('NFKC', '１２．５％')` 的结果是？", "options": ["'１２．５％'（不变）", "'12.5%'", "'125'", "报错"], "answer": 1, "explain": "NFKC 会把全角数字、字母、符号转成半角。注意它也会把全角逗号“，”转成英文逗号“,”，写正则时要考虑到。"}
```

```quiz
{"q": "正则 `\\d+(?:\\.\\d+)?` 能匹配下面哪一组？", "options": ["只能匹配 12", "12、12.5，但不匹配 .5", "只能匹配 12.5", "可以匹配任意字符"], "answer": 1, "explain": "`\\d+` 至少一位整数，`(?:\\.\\d+)?` 可选的小数部分。`?:` 表示这个分组不参与捕获。"}
```

```quiz
{"q": "“不良贷款率下降”被关键词法判为负面，说明关键词法的什么问题？", "options": ["速度太慢", "不理解语境：同一个词对不同指标含义相反（成本/不良率下降是好事）", "正则写错了", "没有去重"], "answer": 1, "explain": "这类语义问题正是大模型擅长的。但关键词基线依然有价值：便宜、可解释，可以当作对照组。"}
```

## 2. 仿写：扩展清洗规则与指标抽取

```python mimic
import re
import unicodedata

texts = [
    "光明证券：2024年上半年经纪业务收入同比增长２０．１％，自营业务收入同比下降5.5%。",
    "（来源：某财经网）海川制药研发投入达到12.3亿元，净利润同比增长30%。 点击查看更多>>",
]

def clean(s):
    s = unicodedata.normalize("NFKC", s)
    # TODO 1：删除括号里的来源说明，例如 “(来源:某财经网)”（提示：NFKC 后括号和冒号都变成了半角）
    # TODO 2：删除 “点击查看更多>>” 这类尾巴
    return re.sub(r"\s+", " ", s).strip()

# TODO 3：把 “经纪业务收入|自营业务收入” 也加入指标列表
pattern = re.compile(r"(营业收入|净利润)[^。;]*?同比(增长|下降)(\d+(?:\.\d+)?)%")
for t in texts:
    c = clean(t)
    print(c)
    print("   抽取:", pattern.findall(c))

# TODO 4（选做）：写一个正则抽取 “xx达到12.3亿元” 里的金额
```

## 3. 手写挑战

1. `clean_text(raw)`：依次完成 HTML 实体反转义、去标签、NFKC、删除“免责声明”（中英文冒号均可）及其后所有内容、所有连续空白变成一个空格并去首尾空白。
2. `extract_yoy(text)`：返回列表，每个元素是 `{"metric": 指标名, "pct": 带符号的百分比 float}`。
   指标名限定在 `METRICS` 中；“增长 / 上升”为正，“下降 / 减少”为负；指标名和“同比”之间可以有任意**非句号、非分号**的字符。

```python challenge
import re
import html
import unicodedata

METRICS = ["营业收入", "营收", "归母净利润", "净利润", "经营现金流"]

def clean_text(raw):
    pass

def extract_yoy(text):
    pass
```

```python check
_raw = "<p>测试公司&amp;子公司：营收同比增长１０．５％，\n\n  净利润同比下降2%。</p>免责声明：仅供参考。\n更多内容"
_c = clean_text(_raw)
assert _c == "测试公司&子公司:营收同比增长10.5%, 净利润同比下降2%。", f"clean_text 结果不对：{_c!r}"
assert clean_text("A  B\tC  免责声明:xx") == "A B C", "英文冒号的免责声明也要删除，且要去首尾空白"
_r = extract_yoy("2024年归母净利润为5亿元，同比增长12.5%；经营现金流同比减少3%。营业收入同比上升0.8%")
assert isinstance(_r, list), "extract_yoy 应返回 list"
_d = {x["metric"]: x["pct"] for x in _r}
assert _d.get("归母净利润") == 12.5, f"归母净利润应为 +12.5，你的结果 {_r}（注意“归母净利润”不要被识别成“净利润”）"
assert _d.get("经营现金流") == -3.0, "“减少”应为负数"
assert _d.get("营业收入") == 0.8, "“上升”应为正数"
assert len(_r) == 3, f"应抽到 3 条，实际 {len(_r)}"
assert extract_yoy("净利润为3亿元。同比增长5%") == [], "跨句号的不应匹配"
print("✅ 全部检查通过")
```

```python solution
import re
import html
import unicodedata

METRICS = ["营业收入", "营收", "归母净利润", "净利润", "经营现金流"]

def clean_text(raw):
    s = html.unescape(raw)
    s = re.sub(r"<[^>]+>", "", s)
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"免责声明[:：].*$", "", s, flags=re.S)
    return re.sub(r"\s+", " ", s).strip()

# 长的指标名放前面更稳妥：例如同时有 “净利润” 和 “净利润率” 时，优先匹配更长的那个
_METRIC_RE = "|".join(sorted(map(re.escape, METRICS), key=len, reverse=True))
_YOY = re.compile(rf"({_METRIC_RE})[^。；;]*?同比(增长|上升|下降|减少)(\d+(?:\.\d+)?)%")

def extract_yoy(text):
    out = []
    for metric, direction, pct in _YOY.findall(text):
        sign = 1 if direction in ("增长", "上升") else -1
        out.append({"metric": metric, "pct": sign * float(pct)})
    return out

print(extract_yoy(clean_text("营收同比增长１５％，归母净利润同比下降2.5%。")))
```

## 面试高频问答

- **Q：金融文本处理和通用 NLP 有什么不同？** —— 数字和单位极其重要（“亿元 / 万元”、“百分点 / %”）；同一个词在不同指标下情绪相反；时效性强；有大量模板化文字（免责声明、风险提示）。
- **Q：中文分词怎么做？** —— 常用 jieba、pkuseg；也可以不分词，用**字 n-gram**（下一节 RAG 检索就用字二元组，简单又不依赖词典）；大模型则用自己的 tokenizer。
- **Q：正则和大模型怎么分工？** —— 结构化、确定性的抽取（日期、金额、百分比）优先正则，可审计、零成本；语义判断、归纳、非标准表述交给大模型，再用正则 / 规则做结果校验。

> ✅ **下一步**：把清洗好的文本交给大模型——怎么写 prompt，怎么把它“随性”的输出解析成可靠的结构化数据。
