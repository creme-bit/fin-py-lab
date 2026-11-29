# 路线图与扩展改造思路

原则：**先把“学习 + 代码演示 + 练习”这条主链路用扎实，再按需加功能**。下面每一项都标注了需要改动的位置，现有课程内容不受影响。

## v0.2 · 内容扩充（个人使用阶段）

- **单元 D（按需选做）**：ARIMA / LSTM 时序预测小样；期权定价（Black-Scholes 公式 + 蒙特卡洛 + Greeks）；组合优化（均值-方差、风险平价，`scipy.optimize`）。
  → 只需新增 Markdown + 在 `courses.json` 把 uD 的 `status` 改成 `ready`。
- **面试题库页**：把各课“面试高频问答”汇总成可随机抽题的复习页（新增 `content/interview.md` + 一个路由）。
- **限时模拟模式**：手写挑战加计时器、隐藏参考答案（只改 `app.js` 的 challenge 组件）。
- **错题本**：记录答错的理解小问题（`storage.js` 新增字段，`schema` 升级为 2）。

## v0.3 · 规模扩容（超出实习生基础要求的部分）

- 真实数据：用 `akshare` / `yfinance` 在**本地**脚本里拉取，存成小 CSV 放进仓库供网页读取（注意数据授权）。
- 更大规模回测：事件驱动框架、多资产组合、交易约束（T+1、涨跌停）——放在本地 Notebook 课程中，网页只展示结果。
- 运行性能：把 `runner.js` 移到 Web Worker（运行时页面不卡、可中断超时代码）。
- 向量检索 RAG：本地脚本接 embedding API + `faiss` / `chromadb`。

## v1.0 · 开放给他人

| 需求 | 改造方式 | 改动位置 |
|---|---|---|
| 多设备同步 / 用户账号 | 接入托管后端（如 Supabase、Firebase）或 GitHub OAuth | `config.features.accounts = true`；在 `storage.js` 实现 `RemoteStore`（与 `LocalStore` 同接口） |
| 评论讨论 | giscus（基于 GitHub Discussions，免费、无后端） | `config.features.comments = true`；在课程页底部插入 giscus 脚本 |
| 访问统计 | Plausible / Umami 等隐私友好方案 | `config.features.analytics = true`；`index.html` 插入统计脚本 |
| AI 助教对访客免 Key 开放（方案 B） | v0.2 已实现“自带 Key”版（`assets/js/ai.js`）。开放给他人时加一个 Serverless 代理（Cloudflare Workers / Vercel Functions）保管 API Key、做限流与用量上限 | 把 `config.ai.baseUrl` 指向代理地址，`ai.js` 去掉 Authorization 头；**Key 永远不出现在前端** |
| 自定义域名 | 仓库 Settings → Pages → Custom domain | 新增 `CNAME` 文件 |
| 多作者协作 | PR + `check-lessons` CI 把关内容质量 | 已具备 |

## v2.0 · 商业化改造（仅思路，首版不实现）

- **内容分层**：`courses.json` 每节课已有 `access` 字段（当前全为 `free`）。将来可设为 `member` 等，由 `access.js` 的 `check()` 根据登录态判断。
- **注意**：纯静态站点的“隐藏”无法真正保护付费内容（文件可被直接下载）。真正付费的课程内容需要放到**需鉴权的后端接口**返回，而不是放在公开仓库里。届时把付费内容移到私有仓库 / 对象存储，公开仓库只保留免费部分。
- **支付**：接入第三方支付平台，由后端处理回调并更新用户等级；前端只读等级。
- **合规**：收集用户数据需隐私政策；涉及投资内容需明确“仅供学习，不构成投资建议”；示例数据确保为虚构或已获授权。

## 不打算做的

- 自建复杂后端集群、大型数据库（与“学习站”的定位不符，托管服务足够）
- 实时行情、交易下单功能
