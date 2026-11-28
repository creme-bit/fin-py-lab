"""
本地调用真实大模型的 RAG 小样（对应课程 C-4）。

- 支持任何 OpenAI 兼容接口（POST {base_url}/chat/completions）
- 只用 Python 标准库，无需额外安装依赖
- 没有配置 API Key 时自动使用模拟模型，保证脚本总能跑通

配置：在项目根目录复制 .env.example 为 .env 并填写，或直接设置环境变量：
    LLM_API_KEY=你的key
    LLM_BASE_URL=https://api.openai.com/v1        # 换成你使用的服务商的兼容地址
    LLM_MODEL=gpt-4o-mini                         # 换成对应的模型名

运行：python practice/llm_api_demo.py
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

KB = [
    "资产质量：截至2024年末，不良贷款余额为215.7亿元，不良贷款率为1.08%，较年初下降0.04个百分点；拨备覆盖率为268.4%。",
    "资本管理：核心一级资本充足率为10.86%，一级资本充足率为12.15%，资本充足率为15.02%。",
    "零售业务：信用卡不良率上升至2.31%，本行已收紧信用卡授信政策。",
    "金融科技：全年科技投入86.4亿元，占营业收入的6.7%。",
    "风险提示：对公房地产贷款不良率为3.65%，较年初上升0.42个百分点。",
    "利润分配：董事会建议每10股派发现金股利3.2元（含税），现金分红比例为30.1%。",
]  # 虚构数据，仅供练习


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """极简 .env 读取（不覆盖已存在的环境变量）。"""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def bigrams(text: str) -> set[str]:
    s = re.sub(r"[^\w]", "", text.lower())
    return {s[i:i + 2] for i in range(len(s) - 1)}


def retrieve(question: str, docs: list[str], k: int = 2) -> list[str]:
    q = bigrams(question)
    ranked = sorted(docs, key=lambda d: len(q & bigrams(d)), reverse=True)
    return ranked[:k]


def build_rag_prompt(question: str, chunks: list[str]) -> str:
    ctx = "\n".join(f"[{i}] {c}" for i, c in enumerate(chunks, 1))
    return ("请只根据下列资料回答问题，每句话后标注引用编号，如[1]。\n"
            "如果资料中没有答案，只回答“资料中未提及”。不要编造任何数字。\n\n"
            f"资料：\n{ctx}\n\n问题：{question}\n回答：")


def verify_answer(answer: str, chunks: list[str]) -> dict:
    citations = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})
    if "资料中未提及" in answer:
        return {"citations": citations, "valid": True, "problems": []}
    problems = [] if citations else ["缺少引用"]
    valid = [c for c in citations if 1 <= c <= len(chunks)]
    problems += [f"引用越界: {c}" for c in citations if c not in valid]
    source = "\n".join(chunks[c - 1] for c in valid)
    problems += [f"数字无出处: {n}" for n in re.findall(r"\d+(?:\.\d+)?", re.sub(r"\[\d+\]", "", answer)) if n not in source]
    return {"citations": citations, "valid": not problems, "problems": problems}


def mock_llm(prompt: str) -> str:
    question = prompt.split("问题：")[-1]
    best, best_score = None, 0
    for idx, chunk in re.findall(r"^\[(\d+)\] (.+)$", prompt, re.M):
        for sent in re.split(r"[。；]", chunk):
            score = len(bigrams(question) & bigrams(sent))
            if score > best_score:
                best, best_score = (idx, sent), score
    if best is None or best_score < 2:
        return "资料中未提及。"
    return f"根据资料，{best[1].split('：')[-1]}[{best[0]}]。"


def call_llm(prompt: str) -> tuple[str, str]:
    """返回 (回答, 来源说明)。"""
    key = os.environ.get("LLM_API_KEY")
    if not key:
        return mock_llm(prompt), "模拟模型（未配置 LLM_API_KEY）"
    base = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("LLM_MODEL", "gpt-4o-mini")
    body = json.dumps({"model": model, "temperature": 0,
                       "messages": [{"role": "user", "content": prompt}]}).encode("utf-8")
    req = urllib.request.Request(f"{base}/chat/completions", data=body,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip(), f"{model} @ {base}"
    except urllib.error.HTTPError as e:
        raise SystemExit(f"API 返回错误 {e.code}：{e.read().decode('utf-8', 'ignore')[:300]}")
    except urllib.error.URLError as e:
        raise SystemExit(f"网络错误：{e.reason}（检查 LLM_BASE_URL 和网络/代理设置）")


def main():
    load_dotenv()
    for q in ["不良贷款率是多少？", "科技投入占营业收入的比例是多少？", "明年的盈利预测是多少？"]:
        chunks = retrieve(q, KB)
        answer, source = call_llm(build_rag_prompt(q, chunks))
        check = verify_answer(answer, chunks)
        print(f"问：{q}\n答（{source}）：{answer}\n校验：{'✅ 通过' if check['valid'] else '❌ ' + '；'.join(check['problems'])}\n")


if __name__ == "__main__":
    main()
