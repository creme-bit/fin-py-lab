# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
