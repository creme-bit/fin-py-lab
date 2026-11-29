/**
 * 全站配置（唯一需要改的配置文件）
 * ------------------------------------------------------------
 * 首版：纯个人使用，所有 features 默认关闭。
 * 未来公开分享 / 商业化时，只需在这里打开开关，并实现对应模块
 * （storage.js 的 RemoteStore、access.js 的策略），不需要改课程内容。
 */
window.APP_CONFIG = {
  siteName: "FinPy Lab",
  version: "0.2.0",

  // 浏览器内 Python（Pyodide）版本。0.27.7 自带 numpy/pandas/scikit-learn/matplotlib/lightgbm
  pyodideVersion: "0.27.7",
  pyodideBase: "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/",

  // 课程目录文件
  catalogUrl: "content/courses.json",

  // 进度存储后端："local"（浏览器 localStorage）。未来可增加 "remote"
  storage: "local",

  // —— 扩展开关（首版全部关闭，不写死任何盈利逻辑）——
  features: {
    accounts: false,   // 用户登录（未来：GitHub OAuth / Supabase Auth 等）
    accessControl: false, // 课程访问控制（未来：按 lesson.access 字段判断）
    analytics: false,  // 访问统计（未来：Plausible / Umami 等隐私友好方案）
    comments: false,   // 评论区（未来：giscus，基于 GitHub Discussions）
    aiAssistant: true, // AI 助教（方案 A：学习者自带 DeepSeek Key，只存在自己的浏览器里）
  },

  // AI 助教配置（OpenAI 兼容接口；换成自建代理即为方案 B）
  ai: {
    baseUrl: "https://api.deepseek.com",
    defaultModel: "deepseek-flash",
    models: [
      ["deepseek-flash", "deepseek-flash（快、便宜，推荐）"],
      ["deepseek-v4-pro", "deepseek-v4-pro（更强、更慢）"],
    ],
  },
};
