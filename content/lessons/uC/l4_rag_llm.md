> 🎯 **本节目标**：把检索 → 拼 prompt → 调用大模型 → 校验答案串成一个完整 RAG 原型；重点手写**引用校验**和**数字一致性校验**——金融场景对“编数字”零容忍。最后学会在本地用真实 API（OpenAI 兼容接口）调用大模型。

## 1. 理解：RAG 的最后一公里

```
问题 ─► 检索 top-k 块 ─► 拼 prompt：
          [1] 块一
          [2] 块二      + 规则：只根据资料回答；每句标注引用 [n]；资料没有就回答“资料中未提及”
          [3] 块三
       ─► 大模型生成 ─► 程序校验：引用编号合法？答案里的数字在被引用的资料里出现过吗？
```

**为什么要程序校验？** 即使有资料，模型仍可能：引用不存在的编号、把 1.08% 写成 1.8%、把两个块的数字张冠李戴。金融场景里，**一个错数字比没有答案更糟**。数字一致性校验虽然简单粗暴，却能拦下大部分低级幻觉。

**关于真实 API**：国内外主流大模型大多提供 **OpenAI 兼容接口**（`POST {base_url}/chat/completions`），换模型通常只需换 `base_url`、`model` 和 key。
⚠️ **API Key 绝不能写进网页或提交到 GitHub**：网页源码人人可见。本地用环境变量，`.env` 文件加入 `.gitignore`。所以网页里我们用模拟模型，真实调用放在本地脚本 `practice/llm_api_demo.py`。

```python demo
import os
import re
import json
import numpy as np

KB = [
    "资产质量：截至2024年末，不良贷款余额为215.7亿元，不良贷款率为1.08%，较年初下降0.04个百分点；拨备覆盖率为268.4%。",
    "资本管理：核心一级资本充足率为10.86%，一级资本充足率为12.15%，资本充足率为15.02%。",
    "零售业务：信用卡不良率上升至2.31%，本行已收紧信用卡授信政策。",
    "金融科技：全年科技投入86.4亿元，占营业收入的6.7%。",
    "风险提示：对公房地产贷款不良率为3.65%，较年初上升0.42个百分点。",
    "利润分配：董事会建议每10股派发现金股利3.2元（含税），现金分红比例为30.1%。",
]

def bigrams(text):
    s = re.sub(r"[^\w]", "", text.lower())
    return [s[i:i + 2] for i in range(len(s) - 1)]

def retrieve(question, docs, k=2):
    """极简检索：按共同二元组数量打分（上一节的 TF-IDF 也可以直接替换进来）。"""
    q = set(bigrams(question))
    scores = [len(q & set(bigrams(d))) for d in docs]
    return [docs[i] for i in np.argsort(scores)[::-1][:k]]

def build_prompt(question, chunks):
    ctx = "\n".join(f"[{i}] {c}" for i, c in enumerate(chunks, 1))
    return (f"你是严谨的银行业分析助手。请只根据下列资料回答问题，每句话后标注引用编号，如[1]。\n"
            f"如果资料中没有答案，只回答“资料中未提及”。不要编造任何数字。\n\n资料：\n{ctx}\n\n问题：{question}\n回答：")

def mock_llm(prompt, hallucinate=False):
    """模拟大模型：从资料里挑最相关的一句作答。hallucinate=True 时故意改错数字。"""
    question = prompt.split("问题：")[-1]
    ctx = re.findall(r"^\[(\d+)\] (.+)$", prompt, re.M)
    best, best_score = None, 0
    for idx, chunk in ctx:
        for sent in re.split(r"[。；]", chunk):
            score = len(set(bigrams(question)) & set(bigrams(sent)))
            if score > best_score:
                best, best_score = (idx, sent), score
    if best is None or best_score < 2:
        return "资料中未提及。"
    idx, sent = best
    if hallucinate:
        sent = re.sub(r"\d+\.\d+", lambda m: str(round(float(m.group()) * 1.5, 2)), sent, count=1)
    return f"根据资料，{sent.split('：')[-1]}[{idx}]。"

def call_llm(prompt):
    """真实调用（OpenAI 兼容接口）。没有配置 API Key 时自动退回模拟模型。"""
    key = os.environ.get("LLM_API_KEY")
    if not key:
        return mock_llm(prompt)
    import urllib.request
    body = json.dumps({"model": os.environ.get("LLM_MODEL", "gpt-4o-mini"), "temperature": 0,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1") + "/chat/completions",
                                 data=body, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())["choices"][0]["message"]["content"]

def check_numbers(answer, chunks):
    cited = [int(n) for n in re.findall(r"\[(\d+)\]", answer)]
    nums = re.findall(r"\d+(?:\.\d+)?", re.sub(r"\[\d+\]", "", answer))
    source = "".join(chunks[c - 1] for c in cited if 1 <= c <= len(chunks))
    return [n for n in nums if n not in source]

for q in ["不良贷款率是多少？", "科技投入占营业收入的比例是多少？", "明年的盈利预测是多少？"]:
    chunks = retrieve(q, KB, k=2)
    prompt = build_prompt(q, chunks)
    ans = call_llm(prompt)
    bad = check_numbers(ans, chunks)
    print(f"问：{q}\n答：{ans}\n校验：{'✅ 数字均有出处' if not bad else '❌ 可疑数字 ' + str(bad)}\n")

print("—— 模拟一次“幻觉” ——")
q = "不良贷款率是多少？"
chunks = retrieve(q, KB)
ans = mock_llm(build_prompt(q, chunks), hallucinate=True)
print("答：", ans, "→ 可疑数字：", check_numbers(ans, chunks))
print("\n（第一个问题的完整 prompt 如下）\n" + build_prompt("不良贷款率是多少？", retrieve("不良贷款率是多少？", KB)))
```

```quiz
{"q": "RAG prompt 中要求“资料中没有答案就回答‘资料中未提及’”，主要是为了？", "options": ["让回答更短", "给模型一个合法的“拒答”出口，减少它为了回答而编造", "节省 token", "让检索更准"], "answer": 1, "explain": "不给出口时，模型倾向于“总要说点什么”。配合程序校验，可以统计拒答率来评估知识库覆盖度。"}
```

```quiz
{"q": "为什么 API Key 不能直接写在部署到 GitHub Pages 的网页 JS 里？", "options": ["会让网页变慢", "静态网页源码对所有访问者可见，Key 会被盗用产生费用", "GitHub 不支持 JS", "API 不允许浏览器调用"], "answer": 1, "explain": "未来要在网站里开放大模型功能，需要加一个后端代理（例如 Serverless 函数）保管 Key，并做限流——这正是架构里预留的扩展点。"}
```

```quiz
{"q": "答案“不良贷款率为1.62%[1]”，而资料 [1] 里写的是 1.08%。数字一致性校验会？", "options": ["通过", "标记 1.62 为可疑数字", "报语法错误", "自动改成 1.08"], "answer": 1, "explain": "校验只做发现、不做修正。发现后可以重试、降级为直接展示原文，或交给人工复核。"}
```

## 2. 仿写：让检索返回更多块并加上元数据

```python mimic
import re
import numpy as np

KB = [
    {"text": "2024年不良贷款率为1.08%，较年初下降0.04个百分点。", "year": 2024, "section": "资产质量"},
    {"text": "2023年不良贷款率为1.12%，拨备覆盖率为263.2%。", "year": 2023, "section": "资产质量"},
    {"text": "2024年科技投入86.4亿元，占营业收入的6.7%。", "year": 2024, "section": "金融科技"},
]

def bigrams(text):
    s = re.sub(r"[^\w]", "", text)
    return set(s[i:i + 2] for i in range(len(s) - 1))

def retrieve(question, docs, k=1, year=None):
    # TODO 1：如果给了 year，先只保留该年份的文档（元数据过滤）
    cands = docs
    scores = [len(bigrams(question) & bigrams(d["text"])) for d in cands]
    return [cands[i] for i in np.argsort(scores)[::-1][:k]]

def build_prompt(question, chunks):
    # TODO 2：在每块前面加上来源信息，例如 "[1]（2024年·资产质量）……"
    ctx = "\n".join(f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1))
    return f"只根据资料回答并标注引用。\n资料：\n{ctx}\n问题：{question}"

print(build_prompt("不良贷款率是多少？", retrieve("不良贷款率是多少？", KB, k=2)))
print()
print(build_prompt("2023年不良贷款率是多少？", retrieve("不良贷款率是多少？", KB, k=1, year=2023)))
```

## 3. 手写挑战

1. `build_rag_prompt(question, chunks)`：返回字符串，必须包含：每个块单独一行、格式为 `[编号] 块内容`（编号从 1 开始，按顺序）；问题原文；以及“资料中未提及”这条拒答规则。
2. `verify_answer(answer, chunks)`：返回 `{"citations": [...], "valid": bool, "problems": [...]}`：
   - `citations`：答案中所有 `[n]` 的编号，去重、升序的 int 列表；
   - 若答案包含“资料中未提及”：直接 `valid=True`、`problems=[]`；
   - 否则依次检查：没有任何引用 → 问题 `"缺少引用"`；编号不在 1..len(chunks) → 问题 `"引用越界: n"`；
     去掉 `[n]` 标记后，答案中的每个数字（`\d+(?:\.\d+)?`）都必须出现在**至少一个合法的被引用块**里，否则 → 问题 `"数字无出处: x"`；
   - `valid = (problems 为空)`。

```python challenge
import re

def build_rag_prompt(question, chunks):
    pass

def verify_answer(answer, chunks):
    pass
```

```python check
_chunks = ["不良贷款率为1.08%，拨备覆盖率为268.4%。", "科技投入86.4亿元，占营业收入的6.7%。"]
_p = build_rag_prompt("科技投入多少？", _chunks)
assert isinstance(_p, str), "build_rag_prompt 应返回字符串"
_lines = _p.splitlines()
assert "[1] " + _chunks[0] in _lines and "[2] " + _chunks[1] in _lines, "每个块应单独一行，格式为 “[编号] 内容”"
assert _p.index("[1] ") < _p.index("[2] "), "块应按顺序编号"
assert "科技投入多少？" in _p and "资料中未提及" in _p, "应包含问题和拒答规则"
_v = verify_answer("科技投入为86.4亿元[2]，占比6.7%[2]。", _chunks)
assert _v == {"citations": [2], "valid": True, "problems": []}, f"正确答案应通过：{_v}"
_v = verify_answer("不良贷款率为1.8%[1]。", _chunks)
assert _v["valid"] is False and "数字无出处: 1.8" in _v["problems"], f"1.8 不在资料中，应被发现：{_v}"
_v = verify_answer("科技投入86.4亿元。", _chunks)
assert _v["valid"] is False and "缺少引用" in _v["problems"], f"没有引用应报错：{_v}"
_v = verify_answer("拨备覆盖率为268.4%[1][3]。", _chunks)
assert _v["citations"] == [1, 3] and "引用越界: 3" in _v["problems"], f"越界引用应报错：{_v}"
_v = verify_answer("不良贷款率为1.08%[2]。", _chunks)
assert _v["valid"] is False and "数字无出处: 1.08" in _v["problems"], "数字必须出现在“被引用的”块里，而不是任意块"
assert verify_answer("资料中未提及。", _chunks)["valid"] is True, "拒答应视为合法"
print("✅ 全部检查通过")
```

```python solution
import re

def build_rag_prompt(question, chunks):
    ctx = "\n".join(f"[{i}] {c}" for i, c in enumerate(chunks, 1))
    return ("请只根据下列资料回答问题，每句话后标注引用编号，如[1]。\n"
            "如果资料中没有答案，只回答“资料中未提及”。不要编造任何数字。\n\n"
            f"资料：\n{ctx}\n\n问题：{question}\n回答：")

def verify_answer(answer, chunks):
    citations = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})
    if "资料中未提及" in answer:
        return {"citations": citations, "valid": True, "problems": []}
    problems = []
    if not citations:
        problems.append("缺少引用")
    valid_cites = [c for c in citations if 1 <= c <= len(chunks)]
    problems += [f"引用越界: {c}" for c in citations if c not in valid_cites]
    source = "\n".join(chunks[c - 1] for c in valid_cites)
    for num in re.findall(r"\d+(?:\.\d+)?", re.sub(r"\[\d+\]", "", answer)):
        if num not in source:
            problems.append(f"数字无出处: {num}")
    return {"citations": citations, "valid": not problems, "problems": problems}

print(verify_answer("占营业收入的6.7%[2]。", ["a", "科技投入占营业收入的6.7%"]))
```

## 本地调用真实大模型（选做）

1. 在项目根目录复制 `.env.example` 为 `.env`，填入你的 `LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL`（任何 OpenAI 兼容服务均可）；
2. 运行 `python practice/llm_api_demo.py`——它会读取 `.env`，对知识库提问并做引用 / 数字校验；没有配置 Key 时自动使用模拟模型；
3. `.env` 已在 `.gitignore` 中，**不会**被提交到 GitHub。

## 面试高频问答

- **Q：如何评估一个 RAG 系统？** —— 分开评估：检索（召回率@k、MRR：正确块排第几）和生成（答案正确率、忠实度/引用准确率、拒答是否恰当）。准备一个几十条的“问题-标准答案-出处”小测试集，每次改动都跑一遍。
- **Q：怎么降低幻觉？** —— 检索质量优先；prompt 明确“只依据资料”+拒答出口；低 temperature；要求引用；程序校验数字与引用；关键场景人工复核。
- **Q：上线需要考虑什么？（加分）** —— Key 放后端、限流与成本监控、日志与可追溯、敏感数据脱敏、模型版本固定、缓存相同问题的结果。

> 🎉 **首版全部课程完成！** 回到首页，挑 3 个“手写挑战”隔天限时重写，就是最好的面试准备。单元 D（时序模型 / 期权定价 / 组合优化）将在后续版本追加。
