/**
 * AI 助教（方案 A：自带 Key，浏览器直连 DeepSeek）
 * ------------------------------------------------------------
 * - API Key 只保存在“当前浏览器”的 localStorage，不会进入代码仓库，也不会发给 DeepSeek 以外的任何地方
 * - 提问时自动附带：当前课程 / 步骤的讲解文字、你在代码框里写的代码、最近一次运行输出或报错
 * - 流式输出；遇到网络 / 跨域问题时，提供“复制问题去 DeepSeek 网页版”兜底
 * - 未来改成方案 B（服务器代管 Key）：只需把 endpoint() 换成自己的代理地址、去掉 Authorization 头
 */
(function () {
  const cfg = (window.APP_CONFIG && window.APP_CONFIG.ai) || {};
  if (window.APP_CONFIG && window.APP_CONFIG.features && window.APP_CONFIG.features.aiAssistant === false) return;

  const KEY = "finpylab.ai.v1";
  const DEFAULT_MODEL = cfg.defaultModel || "deepseek-flash";
  const MODELS = cfg.models || [["deepseek-flash", "deepseek-flash（快、便宜，推荐）"], ["deepseek-v4-pro", "deepseek-v4-pro（更强、更慢）"]];
  const BASE = (cfg.baseUrl || "https://api.deepseek.com").replace(/\/$/, "");
  const MAX_HISTORY = 10;      // 携带最近几轮对话
  const MAX_CONTEXT = 4000;    // 页面上下文最多字符数

  const SYSTEM = `你是「FinPy Lab」网站里的 AI 助教，学生在学习面向金融机构（大数据 / 机器学习 / 量化）实习岗位的 Python。
学生可能是零基础，请遵守：
1. 用简体中文回答，先给结论，再解释；语言平实，少用术语，必要时用金融场景的小例子。
2. 网站的学习节奏是“先理解 → 再仿写 → 最后独立手写”。当学生在做「手写挑战」时，默认只给思路和提示，不直接给完整答案；除非学生明确说“给我答案”。
3. 解释报错时：先说明报错最后一行的意思，再指出最可能出错的那一行，最后给出改法。
4. 代码用 Markdown 代码块，保持简短，只用 numpy / pandas / scikit-learn / matplotlib / lightgbm 和标准库。
5. 不确定的事情直接说不确定；不要编造数据、函数或库的用法。
6. 不提供具体的投资建议。`;

  // ---------------------------------------------------------------- 设置存取
  function loadSettings() {
    try { return Object.assign({ apiKey: "", model: DEFAULT_MODEL, withContext: true }, JSON.parse(localStorage.getItem(KEY) || "{}")); }
    catch (e) { return { apiKey: "", model: DEFAULT_MODEL, withContext: true }; }
  }
  function saveSettings(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* 忽略 */ } }
  let settings = loadSettings();

  // ---------------------------------------------------------------- 小工具
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  function h(tag, attrs = {}, children = []) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === "class") e.className = v;
      else if (k === "html") e.innerHTML = v;
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? "" : v);
    }
    for (const c of [].concat(children)) if (c != null && c !== false) e.append(c);
    return e;
  }
  const clip = (s, n) => (s.length > n ? s.slice(0, n) + "\n…（后面省略）" : s);

  // AI 返回的 Markdown：禁用原始 HTML，代码块高亮 + 复制按钮
  const mdRenderer = new marked.Renderer();
  mdRenderer.html = (x) => esc(typeof x === "object" ? x.text || x.raw || "" : x);
  function renderMarkdown(text) {
    const div = h("div", { class: "ai-md", html: marked.parse(text, { renderer: mdRenderer }) });
    div.querySelectorAll("pre > code").forEach((code) => {
      try { code.innerHTML = window.hljs.highlight(code.textContent, { language: "python", ignoreIllegals: true }).value; code.classList.add("hljs"); } catch (e) {}
      const btn = h("button", { class: "ai-copy" }, "复制");
      btn.onclick = async () => {
        try { await navigator.clipboard.writeText(code.textContent); } catch (e) {}
        btn.textContent = "已复制 ✓"; setTimeout(() => (btn.textContent = "复制"), 1400);
      };
      code.parentElement.append(btn);
    });
    return div;
  }

  // ---------------------------------------------------------------- 页面上下文
  function pageContext() {
    const lessonTitle = (document.querySelector(".lesson-head h1") || {}).textContent;
    const card = document.querySelector(".step-card:not([hidden])");
    if (!lessonTitle || !card) {
      const crumb = (document.getElementById("crumb") || {}).textContent || "";
      return crumb ? `学生当前在页面：${crumb}` : "";
    }
    const stepTitle = (card.querySelector("h2") || {}).textContent || "";
    // 讲解文字：去掉代码卡片和小测，避免重复
    const prose = card.querySelector(".prose");
    let text = "";
    if (prose) {
      const clone = prose.cloneNode(true);
      clone.querySelectorAll(".code-card, .quiz, .solution").forEach((x) => x.remove());
      text = clone.innerText.replace(/\n{3,}/g, "\n\n").trim();
    }
    const parts = [`课程：${lessonTitle}`, `当前步骤：${stepTitle}`];
    if (text) parts.push(`步骤讲解（节选）：\n${clip(text, 1800)}`);
    card.querySelectorAll(".code-card").forEach((cc, i) => {
      if (cc.closest(".solution") || cc.closest(".quiz")) return;      // 不把参考答案发过去
      const kind = cc.classList.contains("challenge") ? "手写挑战（学生正在写）" : cc.classList.contains("mimic") ? "仿写练习（学生可编辑）" : "示例代码";
      const ta = cc.querySelector("textarea");
      const code = ta ? ta.value : (cc.querySelector("pre code") || {}).textContent || "";
      const out = cc.querySelector(".output:not([hidden])");
      let block = `【代码块 ${i + 1}：${kind}】\n\`\`\`python\n${clip(code, 1500)}\n\`\`\``;
      if (out) block += `\n最近一次运行输出：\n${clip(out.innerText.replace(/^OUTPUT\s*/, ""), 800)}`;
      parts.push(block);
    });
    const quizzes = [...card.querySelectorAll(".quiz")].map((q) => (q.querySelector(".quiz-q") || {}).textContent).filter(Boolean);
    if (quizzes.length) parts.push("本步骤的小测题目：\n- " + quizzes.join("\n- "));
    return clip(parts.join("\n\n"), MAX_CONTEXT);
  }

  // ---------------------------------------------------------------- 面板 DOM
  let messages = [];           // {role, content}
  let controller = null;
  const panel = h("aside", { class: "ai-panel", "aria-label": "AI 助教", "aria-hidden": "true" });
  const list = h("div", { class: "ai-list" });
  const input = h("textarea", { class: "ai-input", rows: "1", placeholder: "问点什么…（Enter 发送，Shift+Enter 换行）" });
  const sendBtn = h("button", { class: "ai-send", title: "发送", html: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>' });
  const ctxToggle = h("input", { type: "checkbox" });
  const ctxLabel = h("span", { class: "ai-ctx-text" });
  const settingsView = h("div", { class: "ai-settings", hidden: true });
  const chatView = h("div", { class: "ai-chat" });

  function buildPanel() {
    const head = h("div", { class: "ai-head" }, [
      h("div", { class: "ai-title" }, [h("span", { class: "ai-dot" }), "AI 助教", h("small", {}, "DeepSeek")]),
      h("div", { class: "ai-head-btns" }, [
        h("button", { class: "ai-icon", title: "清空对话", onclick: () => { stop(); messages = []; renderList(); } , html: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/></svg>' }),
        h("button", { class: "ai-icon", title: "设置", onclick: () => showSettings(settingsView.hidden), html: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>' }),
        h("button", { class: "ai-icon", title: "关闭（Esc）", onclick: close, html: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>' }),
      ]),
    ]);
    ctxToggle.checked = settings.withContext;
    ctxToggle.onchange = () => { settings.withContext = ctxToggle.checked; saveSettings(settings); updateCtxLabel(); };
    const composer = h("div", { class: "ai-composer" }, [
      h("label", { class: "ai-ctx" }, [ctxToggle, ctxLabel]),
      h("div", { class: "ai-inputrow" }, [input, sendBtn]),
    ]);
    chatView.append(list, composer);
    panel.append(head, settingsView, chatView);
    document.body.append(panel);

    input.addEventListener("input", autoGrow);
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(); }
    });
    sendBtn.onclick = () => (controller ? stop() : send());
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && document.body.classList.contains("ai-open")) close(); });
    window.addEventListener("hashchange", () => { updateCtxLabel(); if (!messages.length) renderList(); });
    renderSettings();
    renderList();
  }

  function autoGrow() { input.style.height = "auto"; input.style.height = Math.min(160, input.scrollHeight) + "px"; }

  function updateCtxLabel() {
    const step = document.querySelector(".step-card:not([hidden]) h2");
    ctxLabel.textContent = ctxToggle.checked
      ? (step ? `附带当前步骤「${step.textContent.slice(0, 18)}」和你的代码` : "附带当前页面信息")
      : "不附带页面内容（只发送你输入的问题）";
  }

  // ---------------------------------------------------------------- 设置页
  function renderSettings() {
    settingsView.innerHTML = "";
    const keyInput = h("input", { type: "password", class: "ai-field", placeholder: "sk-…", value: settings.apiKey, autocomplete: "off", spellcheck: "false" });
    const modelSel = h("select", { class: "ai-field" }, MODELS.map(([v, label]) => h("option", { value: v, selected: v === settings.model }, label)));
    const custom = h("input", { class: "ai-field", placeholder: "或填写其他模型名（可选）", value: MODELS.some(([v]) => v === settings.model) ? "" : settings.model });
    const msg = h("div", { class: "ai-hint" });
    settingsView.append(
      h("h3", {}, "连接 DeepSeek"),
      h("p", { class: "ai-hint", html: '1. 到 <a href="https://platform.deepseek.com/api_keys" target="_blank" rel="noopener">DeepSeek 开放平台</a> 注册并创建 API Key，充值少量余额（按用量计费，个人学习用量很小）。<br/>2. 把 Key 粘贴到下面，点保存。' }),
      h("label", { class: "ai-label" }, "API Key"), keyInput,
      h("label", { class: "ai-label" }, "模型"), modelSel, custom,
      h("div", { class: "ai-row" }, [
        h("button", { class: "btn primary", onclick: () => {
          settings.apiKey = keyInput.value.trim();
          settings.model = custom.value.trim() || modelSel.value;
          saveSettings(settings);
          msg.textContent = settings.apiKey ? "已保存 ✓" : "已保存（未填写 Key）";
          if (settings.apiKey) setTimeout(() => showSettings(false), 500);
        } }, "保存"),
        h("button", { class: "btn ghost", onclick: () => { settings.apiKey = ""; saveSettings(settings); keyInput.value = ""; msg.textContent = "已清除本机保存的 Key"; } }, "清除 Key"),
      ]),
      msg,
      h("div", { class: "ai-note", html: `<b>关于安全</b><br/>Key 只保存在<b>这台电脑的这个浏览器</b>里，不会上传到 GitHub，也不会发给 DeepSeek 以外的地方。请不要在公用电脑上保存 Key；不用时可以点「清除 Key」。<br/><br/><b>关于发送的内容</b><br/>开启“附带当前步骤”时，会把当前步骤的讲解、你在代码框里写的代码和运行输出一起发给 DeepSeek，以便它看懂你的问题（不会附带参考答案）。` })
    );
  }

  function showSettings(show) {
    settingsView.hidden = !show;
    chatView.hidden = !!show;
    if (show) renderSettings();
    else { if (!messages.length) renderList(); setTimeout(() => input.focus(), 50); }
  }

  // ---------------------------------------------------------------- 消息列表
  const SUGGEST = [
    ["用更简单的话讲讲这一步", "我没太看懂当前这一步，请用更简单的话、举一个生活或金融里的例子再讲一遍。"],
    ["我的代码哪里有问题？", "请看看我在代码框里写的代码和运行结果，哪里有问题？先给提示，不要直接给完整答案。"],
    ["出一道类似的小练习", "根据当前这一步的知识点，出一道类似的小练习题（附带预期输出，先不要给答案）。"],
    ["面试官会怎么问这个？", "关于当前这一步的知识点，金融机构实习面试可能会怎么问？给出 2 个问题和简洁的参考回答要点。"],
  ];

  function renderList() {
    list.innerHTML = "";
    if (!messages.length) {
      const empty = h("div", { class: "ai-empty" }, [
        h("div", { class: "ai-empty-title" }, "有什么不懂的，随时问"),
        h("p", {}, settings.apiKey ? "我能看到你当前所在的步骤和你写的代码。可以直接问，或者点下面的常用问题：" : "第一次使用，请先点右上角的设置，填入你的 DeepSeek API Key。"),
        settings.apiKey ? h("div", { class: "ai-suggest" }, SUGGEST.map(([label, q]) => h("button", { onclick: () => send(q) }, label)))
          : h("button", { class: "btn primary", onclick: () => showSettings(true) }, "去设置 API Key"),
      ]);
      list.append(empty);
      return;
    }
    for (const m of messages) list.append(bubble(m));
    list.scrollTop = list.scrollHeight;
  }

  function bubble(m) {
    if (m.role === "user") return h("div", { class: "ai-msg user" }, h("div", { class: "ai-bubble" }, m.display || m.content));
    const wrap = h("div", { class: "ai-msg assistant" + (m.error ? " error" : "") });
    if (m.error) {
      wrap.append(h("div", { class: "ai-bubble", html: m.content }));
      if (m.fallback) wrap.append(h("div", { class: "ai-row" }, [
        h("button", { class: "btn sm", onclick: async (e) => { try { await navigator.clipboard.writeText(m.fallback); e.target.textContent = "已复制 ✓"; } catch (err) {} } }, "复制问题（含上下文）"),
        h("a", { class: "btn sm ghost", href: "https://chat.deepseek.com/", target: "_blank", rel: "noopener" }, "打开 DeepSeek 网页版"),
      ]));
      return wrap;
    }
    wrap.append(m.content ? renderMarkdown(m.content) : h("div", { class: "ai-typing" }, [h("i"), h("i"), h("i")]));
    return wrap;
  }

  // ---------------------------------------------------------------- 发送与流式接收
  function endpoint() { return BASE + "/chat/completions"; }

  async function send(text) {
    const q = (text != null ? text : input.value).trim();
    if (!q || controller) return;
    if (!settings.apiKey) { showSettings(true); return; }
    input.value = ""; autoGrow();

    const ctx = settings.withContext ? pageContext() : "";
    const content = ctx ? `【学生当前所在的学习页面】\n${ctx}\n\n【学生的问题】\n${q}` : q;
    messages.push({ role: "user", content, display: q });
    const reply = { role: "assistant", content: "" };
    messages.push(reply);
    renderList();

    const prior = messages.slice(0, -1).filter((m) => !m.error).slice(-MAX_HISTORY * 2);
    // 只有最新一条提问附带页面上下文，更早的提问只保留问题本身，节省 token
    const history = prior.map((m, i) => ({ role: m.role, content: m.role === "user" && i < prior.length - 1 ? (m.display || m.content) : m.content }));
    const payload = { model: settings.model, stream: true, temperature: 0.3, messages: [{ role: "system", content: SYSTEM }, ...history] };

    controller = new AbortController();
    setBusy(true);
    const node = list.lastElementChild;
    try {
      const resp = await fetch(endpoint(), {
        method: "POST", signal: controller.signal,
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + settings.apiKey },
        body: JSON.stringify(payload),
      });
      if (!resp.ok) throw httpError(resp.status, await resp.text().catch(() => ""));
      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buf = "", last = 0;
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += decoder.decode(value, { stream: true });
        const lines = buf.split("\n");
        buf = lines.pop();
        for (const line of lines) {
          const t = line.trim();
          if (!t.startsWith("data:")) continue;
          const data = t.slice(5).trim();
          if (data === "[DONE]") continue;
          try {
            const delta = JSON.parse(data).choices?.[0]?.delta || {};
            if (delta.content) reply.content += delta.content;
          } catch (e) { /* 忽略不完整的片段 */ }
        }
        const now = performance.now();
        if (now - last > 60) { last = now; refresh(node, reply); }
      }
      if (!reply.content) reply.content = "（没有收到回复内容，请稍后重试）";
      refresh(node, reply);
    } catch (err) {
      if (err.name === "AbortError") {
        reply.content = (reply.content || "") + "\n\n*（已停止）*";
        refresh(node, reply);
      } else {
        reply.error = true;
        reply.content = friendlyError(err);
        if (err.network) reply.fallback = `${SYSTEM}\n\n${content}`;
        node.replaceWith(bubble(reply));
      }
    } finally {
      controller = null;
      setBusy(false);
      list.scrollTop = list.scrollHeight;
    }
  }

  function refresh(node, reply) {
    const nearBottom = list.scrollHeight - list.scrollTop - list.clientHeight < 80;
    node.replaceChildren(...bubble(reply).childNodes);
    if (nearBottom) list.scrollTop = list.scrollHeight;
  }

  function httpError(status, body) {
    const e = new Error(body.slice(0, 200));
    e.status = status;
    return e;
  }

  function friendlyError(err) {
    const s = err.status;
    if (s === 401) return "<b>API Key 无效</b>：请在设置里检查 Key 是否完整、是否已被删除。";
    if (s === 402) return "<b>余额不足</b>：请到 DeepSeek 开放平台充值后再试。";
    if (s === 429) return "<b>请求太频繁</b>：稍等几秒再试。";
    if (s === 400) return `<b>请求参数有误</b>：可能是模型名不对，请在设置里换回默认模型。<br/><small>${esc(err.message)}</small>`;
    if (s >= 500) return "<b>DeepSeek 服务暂时不可用</b>：稍后再试。";
    if (s) return `<b>请求失败（${s}）</b><br/><small>${esc(err.message)}</small>`;
    err.network = true;
    return "<b>连接失败</b>：可能是网络问题，或者浏览器拦截了跨域请求。可以先把问题（已包含当前页面内容）复制到 DeepSeek 网页版里提问。";
  }

  function stop() { if (controller) controller.abort(); }

  function setBusy(b) {
    sendBtn.classList.toggle("stop", b);
    sendBtn.title = b ? "停止" : "发送";
    sendBtn.innerHTML = b
      ? '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>'
      : '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  }

  // ---------------------------------------------------------------- 打开 / 关闭
  function open(prefill) {
    document.body.classList.add("ai-open");
    panel.setAttribute("aria-hidden", "false");
    updateCtxLabel();
    if (!settings.apiKey) { showSettings(true); return; }
    showSettings(false);
    if (prefill) { input.value = prefill; autoGrow(); }
    setTimeout(() => input.focus(), 250);
  }
  function close() {
    document.body.classList.remove("ai-open");
    panel.setAttribute("aria-hidden", "true");
  }

  // 顶栏按钮
  function mountButton() {
    const right = document.querySelector(".topbar-right");
    if (!right) return;
    const btn = h("button", { class: "ai-launch", title: "AI 助教", onclick: () => (document.body.classList.contains("ai-open") ? close() : open()) }, [
      h("span", { html: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/></svg>' }),
      h("span", {}, "问 AI"),
    ]);
    right.prepend(btn);
  }

  buildPanel();
  mountButton();

  // 对外接口：页面其他地方（例如报错输出）可以一键提问
  window.AIAssistant = {
    open,
    ask(question) { open(); if (settings.apiKey) send(question); },
  };
})();
