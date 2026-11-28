# 架构说明

## 总体设计

```
浏览器
 ├─ index.html ── 加载 config → storage → access → runner → app
 ├─ app.js     ── 读 content/courses.json 生成目录
 │               └─ 读 lessons/*.md，用 marked 渲染，特殊代码块替换为交互组件
 ├─ runner.js  ── 懒加载 Pyodide（WebAssembly CPython），每次运行使用全新命名空间
 ├─ storage.js ── window.Store：进度 / 笔记 / 草稿（当前实现：localStorage）
 └─ access.js  ── window.Access：访问策略（当前实现：全部放行）
```

没有构建步骤、没有后端、没有数据库。

## 三个设计原则

1. **内容与程序分离**：课程是 Markdown，程序只负责渲染。加课 / 改课不需要懂前端。
2. **每段代码自包含**：每个代码块单独运行、自己生成数据。网页、本地 .py、Notebook、CI 自检四处结果一致。
3. **扩展点集中**：未来的账号、同步、权限、统计都只动 `config.js` / `storage.js` / `access.js`，不改课程内容和渲染逻辑。

## 分步学习：Markdown 如何变成步骤卡片（v0.2）

- 每个 `## 二级标题` 开始一个新步骤；步骤标题里含“理解 / 仿写 / 手写 / 面试 / 小结”时，会自动标注步骤类型；
- 一个大节里出现的 `### 三级标题`，若前面已有内容，会再拆成独立步骤（避免单步过长）；
- 同一大节中的所有 ```quiz 题目统一收进紧随其后的「随堂小测」步骤；
- 第一个 `##` 之前的内容（通常是 🎯 本节目标）并入第一步，也会显示在本节回顾卡片上；
- 学习者在每步点「已掌握，继续」，全部掌握后进入「本节回顾」；整章完成时显示「本章回顾」。

所以写课时只需要控制好标题层级：**一个 `##` / `###` 小节 ≈ 一张 5～15 分钟能读完的卡片**。

## 如何写一节新课

1. 在 `content/lessons/<单元>/` 新建 `xxx.md`；
2. 在 `content/courses.json` 对应单元的 `lessons` 中加一条：
   `{"id": "uA-l6", "title": "...", "minutes": 60, "file": "content/lessons/uA/xxx.md", "tags": [], "access": "free"}`；
3. Markdown 中可用的特殊代码块：

````markdown
```python demo
# 只读示例：高亮 + 复制 + 运行
```

```quiz
{"q": "题干（支持 `行内代码`）", "options": ["A", "B", "C"], "answer": 1, "explain": "解析", "hint": "可选：答错时的温和提示"}
```

```quiz
{"q": "这段代码会打印什么？", "code": "print(1 + 1)", "options": ["11", "2"], "answer": 1, "explain": "预测输出题：自检工具会真实运行 code 并核对答案"}
```

```python mimic
# 仿写区：可编辑，带 TODO 注释
```

```python challenge
# 手写挑战骨架：函数签名 + pass
```

```python check
# 隐藏的自动检查，自动拼接在上面最近的 challenge 后执行
assert ..., "失败时给学习者看的提示"
print("✅ 全部检查通过")
```

```python solution
# 参考答案（默认折叠）
```
````

4. 运行 `python tools/check_lessons.py <课程id>`：它会验证 demo/mimic/solution 都能跑、**solution 能通过 check**、**空白骨架不能通过 check**（防止检查写得太弱）；
5. 运行 `python tools/export_practice.py` 更新本地练习文件。

代码中可以用 `show(df)` 在网页上把 DataFrame 显示为表格（本地退化为 print / Jupyter display）；matplotlib 图会自动显示。图表标签建议用英文（浏览器内无中文字体）。

## 数据存储结构（localStorage key：`finpylab.progress.v1`）

```json
{
  "schema": 1,
  "lessons": { "u0-l1": { "understand": true, "mimic": true, "challenge": false, "updatedAt": "..." } },
  "notes":   { "u0-l1": "我的笔记" },
  "drafts":  { "u0-l1#challenge-1": "写到一半的代码" }
}
```

`schema` 字段用于未来做数据迁移。
