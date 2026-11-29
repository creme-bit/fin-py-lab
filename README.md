# 📈 FinPy Lab · 金融 Python 实习生训练营

面向**金融机构大数据 / 机器学习 / 量化**实习生岗位的 Python 学习网站。
节奏：**先理解 → 再仿写 → 最后独立手写**。每节 1～2 小时，小规模模拟数据，所有代码可以**直接在浏览器里运行**。

- 25 节课：Python 基础（7，含零基础符号入门与选做的本地环境）· 前置清洗 & 特征（5）· 树模型 LightGBM（5）· 回测与绩效（4）· 大模型 RAG 原型（4）
- 分步式学习：每节课拆成几张步骤卡片（核心概念 → 随堂小测 → 仿写 → 手写挑战 → 小结），逐步标记「已掌握」，学完有本节 / 本章回顾
- 每节课：讲解 + 📖示例代码 + 🧠随堂小测（含“预测输出”题）+ ✍️仿写区 + 🔥手写挑战（自动检查）+ 参考答案 + 面试高频问答
- AI 助教：右上角「问 AI」，接入 DeepSeek（自带 Key，只存在自己的浏览器里），自动附带当前步骤与代码；运行报错可一键让 AI 解释
- 界面：极简阅读布局、可折叠章节目录与状态指示、顶部进度条、IDE 风格代码卡片（行号 / 复制 / 运行）；无积分、排行榜等游戏化元素
- 纯静态网站，零后端、零数据库，托管在 GitHub Pages，免费

---

## 1. 项目结构

```
fin-py-lab/
├── index.html                  # 网站入口（单页应用）
├── assets/
│   ├── css/style.css           # 样式（自动适配深色模式、手机）
│   ├── js/
│   │   ├── config.js           # ★ 全站配置 & 扩展开关（唯一需要改的配置）
│   │   ├── storage.js          # 进度存储层（扩展点：未来换成云端同步）
│   │   ├── access.js           # 访问策略层（扩展点：未来登录 / 会员）
│   │   ├── runner.js           # 浏览器内 Python 运行器（Pyodide）
│   │   ├── ai.js               # AI 助教面板（DeepSeek，自带 Key）
│   │   └── app.js              # 目录、路由、课程渲染、练习交互
│   └── vendor/                 # 内置第三方库：marked、highlight.js
├── content/
│   ├── courses.json            # ★ 课程目录（加课只改这里 + 新建一个 .md）
│   ├── method.md               # 学习方法 & 版本说明页
│   └── lessons/{basic,u0,uA,uB,uC}/  # 25 节课程 Markdown
├── practice/                   # 本地练习 .py（由工具自动导出）+ llm_api_demo.py
├── notebooks/                  # Jupyter 版本（由工具自动导出）
├── tools/
│   ├── check_lessons.py        # 课程自检：所有示例/答案/检查都能跑通
│   └── export_practice.py      # 导出 practice/ 与 notebooks/
├── docs/
│   ├── ARCHITECTURE.md         # 架构说明 & 如何写新课（含分步规则）
│   ├── UNIT_BASICS.md          # 基础单元说明与衔接关系
│   └── ROADMAP.md              # 后续扩容 / 公开分享 / 商业化改造思路
├── .github/workflows/check.yml # 每次 push 自动跑课程自检
├── requirements.txt            # 本地练习必需依赖（网页内运行不需要）
├── requirements-jupyter.txt    # 可选：Jupyter
├── .env.example                # 大模型 API 配置模板（复制为 .env，不会被提交）
├── .gitignore
└── .nojekyll                   # 让 GitHub Pages 原样发布静态文件
```

---

## 2. 拿到代码后第一步做什么

1. **先在本地把网站跑起来**（下面第 3 节，2 分钟），或直接按第 4 节部署到 GitHub Pages。打开首页，点「开始学习」。
2. 在任意示例代码卡片上点一次「运行」，等右上角显示 **Python 就绪**（首次 10~30 秒）。能看到输出，说明环境没问题。
3. 再做第 4 节，推到 GitHub 开启 Pages，以后手机、平板、公司电脑都能打开学。
4. 然后就按首页的 4 周节奏开始学：每天一节，三个勾打满再往下走。

---

## 3. 本地运行

### 3.1 只看网站（推荐新手，**不需要安装任何 Python 包**）

网站代码在浏览器里运行，你的电脑只需要一个能起静态服务器的 Python（3.8+ 都行）：

```bash
cd fin-py-lab
python -m http.server 8000        # Mac/Linux 可能是 python3
```

浏览器打开 <http://localhost:8000>。

> ⚠️ 不要直接双击 `index.html`：浏览器禁止 `file://` 页面读取课程文件，会显示“无法加载课程目录”。

### 3.2 本地 IDE / Jupyter 练习（建议面试前用）

```bash
cd fin-py-lab
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt

pip install -r requirements-jupyter.txt   # 可选：想用 Jupyter 再装

python tools/export_practice.py       # 生成 practice/*.py 与 notebooks/*.ipynb（仓库里已带一份）
jupyter lab                           # 打开 notebooks/ 学习
python practice/u0/u0_l1_3_challenge.py   # 写完挑战后直接运行，末尾自带自动检查
```

**常见坑**

| 问题 | 解决 |
|---|---|
| `Failed building wheel for argon2-cffi-bindings` | 这是可选的 Jupyter 的依赖，在新版 Python / Mac 上可能需要编译。先只装 `requirements.txt`；Jupyter 改用 `conda install -c conda-forge jupyterlab` |
| 一个包失败后其他包也都没装上 | pip 一批安装时任何一个失败就全部回滚；先 `pip install --upgrade pip`，再单独安装出错的包 |
| `pip install lightgbm` 失败（Mac） | `brew install libomp` 后重装；或改用 conda：`conda install -c conda-forge lightgbm` |
| 安装慢（国内） | `pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple` |
| 图表中文显示成方框 | 课程里图表标签用英文；想用中文加 `plt.rcParams["font.sans-serif"]=["SimHei"]`（Win）/ `["PingFang SC"]`（Mac） |
| Python 版本 | 推荐 3.10~3.12；3.13 也已测试通过 |

### 3.3 改了课程后自检

```bash
python tools/check_lessons.py          # 运行所有课程代码，并验证：参考答案能通过检查、空白骨架不能通过
python tools/export_practice.py        # 同步更新 practice/ 与 notebooks/
```

---

## 4. 推送到 GitHub 并免费托管

### 4.1 创建仓库并推送

1. 登录 GitHub → 右上角 **+** → **New repository**，名称如 `fin-py-lab`，选 **Public**（免费账户的 Pages 需要公开仓库；如果想私有，见 4.3 的其他方案），**不要**勾选 “Add a README”。
2. 在项目目录执行（把 `<你的用户名>` 换掉）：

```bash
cd fin-py-lab
git init
git add .
git commit -m "FinPy Lab v0.1"
git branch -M main
git remote add origin https://github.com/<你的用户名>/fin-py-lab.git
git push -u origin main
```

> 第一次 push 会要求登录：用户名填 GitHub 用户名，**密码要填 Personal Access Token**（GitHub → Settings → Developer settings → Personal access tokens），或者安装 [GitHub Desktop](https://desktop.github.com/) 图形化操作。

### 4.2 开启 GitHub Pages

仓库页面 → **Settings** → 左侧 **Pages** → *Build and deployment*：
- Source：**Deploy from a branch**
- Branch：**main**，文件夹 **/ (root)** → **Save**

1~2 分钟后访问：`https://<你的用户名>.github.io/fin-py-lab/`。以后每次 `git push`，网站自动更新。

仓库 **Actions** 标签页里的 `check-lessons` 会在每次 push 时自动运行全部课程代码，绿色 ✅ 表示内容没坏。

### 4.3 其他免费预览方案

| 方案 | 适合 | 说明 |
|---|---|---|
| **GitHub Pages**（默认） | 公开仓库 | 零配置，push 即发布 |
| **Cloudflare Pages / Netlify / Vercel** | 想用私有仓库 | 连接 GitHub 仓库，构建命令留空、输出目录填 `/`，免费额度对个人足够；国内访问 Cloudflare 通常较稳 |
| **本地 `python -m http.server`** | 离线学习 | 见 3.1 |
| **Google Colab** | 只想跑 Notebook | 打开 `https://colab.research.google.com/github/<用户名>/fin-py-lab/blob/main/notebooks/u0-l1.ipynb` |
| **Binder** | 公开仓库的在线 Jupyter | <https://mybinder.org> 填入仓库地址（启动较慢） |

> 网页里的 Python 环境（Pyodide）从 jsDelivr CDN 加载。如果你所在网络访问它很慢，可以把 `assets/js/config.js` 里的 `pyodideBase` 换成其他镜像，或把 Pyodide 发行包放到自己的静态空间里。

---

## 5. 依赖说明

| 场景 | 需要什么 |
|---|---|
| 网页学习 | 现代浏览器（Chrome / Edge / Safari / Firefox 最新版）+ 能访问 jsDelivr。Python 环境：Pyodide 0.27.7（含 numpy 2.0、pandas 2.2、scikit-learn 1.6、matplotlib 3.8、lightgbm 4.5） |
| 本地练习 | Python 3.10~3.12 + `requirements.txt` |
| 真实大模型调用（可选） | 任何 OpenAI 兼容 API 的 Key，写在 `.env`（见 `.env.example`），运行 `python practice/llm_api_demo.py` |

所有课程代码都在 **pandas 2.2（与网页一致）和 pandas 3.0** 下测试通过。

---

## 6. 当前版本边界（v0.1）

✅ **已实现**：25 节课；分步学习与回顾卡片；浏览器内运行 Python；理解小测验自动判分；仿写 / 手写分区；手写挑战自动检查；参考答案折叠；学习进度、笔记、代码草稿本地保存；进度导入导出；手机适配；深色模式；本地 .py / .ipynb 导出；CI 自检。

🚫 **刻意不做**（超出实习生基础要求或首版范围）：真实行情数据、全市场多年回测、事件驱动回测、深度学习、向量数据库、网页端真实 API 调用、账号 / 云同步 / 评论 / 付费。

详见 [docs/ROADMAP.md](docs/ROADMAP.md)。

---

## 7. 方案优缺点

**优点**
- **新手零环境成本**：网页里就能跑 pandas / sklearn / LightGBM，不用先和 pip、conda 斗争；
- **零运维、零费用**：纯静态文件，GitHub Pages 托管，没有服务器、没有数据库；
- **内容即代码**：一节课 = 一个 Markdown 文件，加课不用碰前端；CI 自动保证所有代码能跑；
- **面试友好**：手写挑战带自动检查，模拟“白板写代码”；一键导出 .py / .ipynb，可在 IDE 里练习；
- **扩展点已预留**：存储层、访问策略层、功能开关、课程 `access` 字段——将来公开 / 商业化时不用推倒重来。

**缺点 / 限制**
- 首次运行要下载约 10~30MB 的 Python 环境（之后有缓存）；低端手机上跑 LightGBM 会稍慢；
- 浏览器内 Python 不能联网调 API、不能读本地文件、不能装任意第三方包（只能用 Pyodide 已收录的）；
- 进度只存在当前浏览器，换设备要手动导出 / 导入；
- 长时间运行的代码会让页面暂时卡住（首版没有放到 Web Worker 中，对小数据足够）；
- 手写检查只验证结果，不评价代码风格——面试前仍建议在本地 IDE 里限时重写。

---

## 8. AI 助教怎么用

1. 到 [DeepSeek 开放平台](https://platform.deepseek.com/api_keys) 创建 API Key 并充值少量余额（按用量计费）；
2. 打开网站，点右上角「问 AI」→ 填入 Key → 保存；
3. 在任意步骤提问，AI 能看到你当前的讲解、你写的代码和运行结果（不会附带参考答案）；代码报错时可点「让 AI 解释这个报错」。

**安全说明**：Key 只保存在你当前浏览器的 localStorage 中，不会写进仓库、不会上传到 GitHub。不要在公用电脑上保存 Key。
别人访问你的网站时，需要填他们自己的 Key 才能使用（你的 Key 不会被他们用到）。
想让访客免 Key 使用，需要改成服务器代管 Key 的方案，见 `docs/ROADMAP.md`。
