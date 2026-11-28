# 本文件由 tools/export_practice.py 从网站课程自动导出
try:  # 在 Jupyter 中 show() 会渲染表格，在普通 Python 中退化为 print
    from IPython.display import display as show
except ImportError:
    show = print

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
