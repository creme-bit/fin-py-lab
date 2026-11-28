# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
