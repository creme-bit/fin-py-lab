> 🎯 **本节目标**：写出一个结构清晰的金融情绪分析 prompt（角色、任务、标签定义、输出格式、少样本示例）；把大模型“不听话”的输出**稳健地**解析成结构化数据；实现“解析失败 → 带错误信息重试”。

> 💡 浏览器里不能安全地放 API Key，所以本节用一个**模拟大模型** `fake_llm` 来复现真实模型常见的输出毛病。真实 API 调用在 C-4 和本地脚本 `practice/llm_api_demo.py` 里。

## 1. 理解：Prompt 的五个组成部分

```
① 角色      你是一名卖方银行业分析师。
② 任务      判断下面这条新闻对该公司股价的短期影响。
③ 规则      “不良率下降”“成本下降”属于正面……；只依据新闻内容，不要编造。
④ 输出格式  只输出 JSON：{"sentiment": "正面|负面|中性", "score": -1~1 的数字, "reason": "不超过 30 字"}
⑤ 少样本    给 1~3 个“输入 → 输出”的示例（few-shot）
```

**为什么要解析得这么小心？** 即使要求“只输出 JSON”，模型仍可能：
- 包一层 Markdown 代码块 ` ```json ... ``` `；
- 在前面加一句“好的，分析如下：”；
- 标签写成规定之外的值（“积极”而不是“正面”）；
- 数字超出范围，或者写成字符串 `"0.8"`。

所以生产代码一定是：**提取 → `json.loads` → 字段校验 → 失败就带着错误信息重试，最多 N 次 → 仍失败则记录并给默认值**。
（很多 API 也提供 JSON mode / 结构化输出 / function calling 来减少这类问题，但校验仍不能省。）

```python demo
import json
import re

ALLOWED = {"正面", "负面", "中性"}

def build_prompt(news, examples):
    shots = "\n\n".join(f"新闻：{n}\n输出：{json.dumps(o, ensure_ascii=False)}" for n, o in examples)
    return f"""你是一名卖方金融分析师。
任务：判断新闻对相关公司股价的短期影响。
规则：
1. 不良贷款率、成本、负债率“下降”属于正面；收入、利润“下降”属于负面。
2. 只依据新闻内容判断，不要引入外部信息。
3. 只输出一个 JSON 对象，格式：{{"sentiment": "正面|负面|中性", "score": -1 到 1 之间的数字, "reason": "不超过30字"}}

示例：
{shots}

新闻：{news}
输出："""

EXAMPLES = [
    ("某银行不良贷款率较年初下降0.1个百分点。", {"sentiment": "正面", "score": 0.5, "reason": "资产质量改善"}),
    ("某车企三季度销量同比下滑20%。", {"sentiment": "负面", "score": -0.6, "reason": "销量大幅下滑"}),
]

# —— 模拟大模型：按调用次数返回各种“不听话”的格式 ——
_calls = {"n": 0}
def fake_llm(prompt):
    _calls["n"] += 1
    replies = [
        '好的，分析结果如下：\n```json\n{"sentiment": "积极", "score": 0.7, "reason": "利润增长"}\n```',   # 标签不合规
        '```json\n{"sentiment": "正面", "score": "0.7", "reason": "利润与收入双增长"}\n```',              # 数字是字符串
    ]
    return replies[min(_calls["n"] - 1, len(replies) - 1)]

def parse(text):
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.S) or re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("没有找到 JSON")
    obj = json.loads(m.group(1) if m.lastindex else m.group(0))
    if obj.get("sentiment") not in ALLOWED:
        raise ValueError(f"sentiment 必须是 {sorted(ALLOWED)} 之一，收到 {obj.get('sentiment')!r}")
    obj["score"] = max(-1.0, min(1.0, float(obj["score"])))
    return obj

def analyze(news, max_retry=3):
    prompt = build_prompt(news, EXAMPLES)
    for attempt in range(1, max_retry + 1):
        reply = fake_llm(prompt)
        try:
            result = parse(reply)
            print(f"第 {attempt} 次：解析成功")
            return result
        except (ValueError, json.JSONDecodeError) as e:
            print(f"第 {attempt} 次：解析失败 → {e}")
            prompt += f"\n\n你上一次的输出不符合要求：{e}。请严格按格式只输出 JSON。"
    return {"sentiment": "中性", "score": 0.0, "reason": "解析失败，默认中性"}

news = "星河科技2024年营业收入同比增长12.5%，净利润同比增长8.3%。"
print(build_prompt(news, EXAMPLES))
print("=" * 40)
print(analyze(news))
```

```quiz
{"q": "prompt 里已经写了“只输出 JSON”，为什么代码里还要做格式提取和字段校验？", "options": ["多余的，可以删掉", "模型输出是概率性的，仍可能带代码块、前缀文字或不合规字段；下游程序必须对此鲁棒", "为了让代码更长", "因为 json.loads 很慢"], "answer": 1, "explain": "把大模型当成一个“不完全可靠的外部服务”来对待：校验、重试、兜底、记录日志。"}
```

```quiz
{"q": "few-shot（少样本示例）的主要作用是？", "options": ["让模型训练得更好", "用具体例子示范输出格式和判断标准，减少歧义", "降低 API 费用", "让模型记住用户"], "answer": 1, "explain": "few-shot 不会改变模型参数，只是在上下文中示范。示例要覆盖边界情况（例如“不良率下降=正面”这种容易判错的）。"}
```

```quiz
{"q": "解析失败后重试时，在 prompt 末尾附上具体错误信息，好处是？", "options": ["没有好处", "让模型知道哪里错了，提高第二次成功的概率", "能让模型永远不出错", "为了符合监管"], "answer": 1, "explain": "这是一种简单的“自我纠错”循环。注意设置最大重试次数，防止死循环和费用失控。"}
```

## 2. 仿写：设计你自己的抽取任务

把任务从“情绪判断”改成“抽取关键财务指标”。

```python mimic
import json
import re

# TODO 1：修改 prompt，让模型输出 {"company": 公司名, "revenue_yoy": 营收同比(数字，单位%), "profit_yoy": 净利润同比(数字)}
def build_prompt(news):
    return f"""你是一名金融数据助理。
任务：从新闻中抽取……（在这里写清楚任务）
输出格式：只输出 JSON：{{"company": "...", "revenue_yoy": 数字, "profit_yoy": 数字}}，没有提到的字段填 null。
新闻：{news}
输出："""

def fake_llm(prompt):
    return '结果：{"company": "海川制药", "revenue_yoy": "15", "profit_yoy": null}'

def parse(text):
    obj = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
    # TODO 2：把 revenue_yoy / profit_yoy 转成 float（None 保持 None）
    # TODO 3：如果 company 为空，raise ValueError("缺少公司名")
    return obj

news = "海川制药2024年营业收入同比增长15%。"
print(build_prompt(news))
print(parse(fake_llm(build_prompt(news))))
```

## 3. 手写挑战

实现 `parse_llm_json(text)`，返回 `{"sentiment": str, "score": float, "reason": str}`：

1. 优先提取 ` ```json ... ``` ` 或 ` ``` ... ``` ` 代码块里的内容；没有代码块就取**第一个 `{` 到最后一个 `}`** 之间的内容；都没有 → `raise ValueError`；
2. `json.loads` 失败 → `raise ValueError`（提示：`json.JSONDecodeError` 本身就是 ValueError 的子类）；
3. `sentiment` 必须在 `{"正面", "负面", "中性"}` 中，否则 `raise ValueError`；
4. `score` 转为 float（可能是字符串），必须在 [-1, 1] 内，否则 `raise ValueError`；
5. `reason` 缺失时为空字符串 `""`；返回结果只包含这三个键。

```python challenge
import json
import re

def parse_llm_json(text):
    pass
```

```python check
_ok = [
    ('{"sentiment": "正面", "score": 0.6, "reason": "利润增长"}', ("正面", 0.6, "利润增长")),
    ('好的：\n```json\n{"sentiment": "负面", "score": "-0.4", "reason": "下滑"}\n```\n希望有帮助', ("负面", -0.4, "下滑")),
    ('```\n{"sentiment": "中性", "score": 0}\n```', ("中性", 0.0, "")),
    ('分析：{"sentiment": "正面", "score": 1, "reason": "超预期", "extra": 1} 以上。', ("正面", 1.0, "超预期")),
]
for _t, (_s, _sc, _r) in _ok:
    _o = parse_llm_json(_t)
    assert isinstance(_o, dict), "应返回 dict"
    assert set(_o) == {"sentiment", "score", "reason"}, f"只应包含三个键：{_o}"
    assert _o["sentiment"] == _s and _o["score"] == _sc and isinstance(_o["score"], float) and _o["reason"] == _r, f"解析结果不对：{_t!r} → {_o}"
_bad = ["没有 JSON", '{"sentiment": "积极", "score": 0.5}', '{"sentiment": "正面", "score": 3}',
        '{"sentiment": "正面", "score": "高"}', '{"sentiment": "正面", score: 0.5}']
for _t in _bad:
    try:
        parse_llm_json(_t)
    except ValueError:
        continue
    raise AssertionError(f"应该对这个输入 raise ValueError：{_t!r}")
print("✅ 全部检查通过")
```

```python solution
import json
import re

ALLOWED = {"正面", "负面", "中性"}

def parse_llm_json(text):
    m = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.S)
    if m:
        raw = m.group(1)
    else:
        i, j = text.find("{"), text.rfind("}")
        if i == -1 or j <= i:
            raise ValueError("没有找到 JSON")
        raw = text[i:j + 1]
    obj = json.loads(raw)                      # JSONDecodeError 是 ValueError 的子类
    if not isinstance(obj, dict):
        raise ValueError("JSON 顶层应为对象")
    sentiment = obj.get("sentiment")
    if sentiment not in ALLOWED:
        raise ValueError(f"非法 sentiment: {sentiment!r}")
    try:
        score = float(obj.get("score"))
    except (TypeError, ValueError):
        raise ValueError(f"score 不是数字: {obj.get('score')!r}")
    if not -1 <= score <= 1:
        raise ValueError(f"score 超出范围: {score}")
    return {"sentiment": sentiment, "score": score, "reason": str(obj.get("reason", ""))}

print(parse_llm_json('```json\n{"sentiment": "正面", "score": "0.3"}\n```'))
```

## 面试高频问答

- **Q：如何让大模型稳定输出结构化结果？** —— 明确的 schema + few-shot；使用 API 的 JSON mode / 结构化输出 / function calling；降低 temperature；程序端校验 + 重试 + 兜底；对关键数字用规则二次核验。
- **Q：temperature 参数是什么？** —— 控制采样随机性。抽取、分类类任务用低温（0~0.3）保证稳定；创意写作用高温。
- **Q：大模型做情绪因子有什么风险？** —— 结果不完全可复现（模型版本更新会变）、成本与延迟、**前视偏差**（模型训练数据可能包含“未来”信息，用它回测历史新闻会虚高）、幻觉。

> ✅ **下一步**：模型只知道训练时的知识，不知道某家公司最新年报写了什么——用 RAG 把资料“喂”给它。先手写检索部分。
