/**
 * FinPy Lab 主程序：目录、路由、课程渲染、练习交互、进度
 * 纯原生 JS，无构建步骤，直接被 GitHub Pages 托管。
 *
 * 课程 Markdown 中的特殊代码块（info string）：
 *   ```python demo       只读示例：高亮 + 复制 + 运行
 *   ```python mimic      仿写区：可编辑 + 运行 + 重置 + 标记完成
 *   ```python challenge  手写挑战：可编辑骨架 + 运行 + 提交检查
 *   ```python check      隐藏的自动检查代码，挂在它前面最近的 challenge 上
 *   ```python solution   参考答案（默认折叠）
 *   ```quiz              理解验证小问题（JSON：q / options / answer / explain）
 */
(function () {
  const cfg = window.APP_CONFIG;
  const $ = (sel, root = document) => root.querySelector(sel);
  const app = $("#app");
  let catalog = null;
  let lessonIndex = []; // 扁平化的课程列表 [{unit, lesson}]

  document.getElementById("siteName").textContent = cfg.siteName;

  // ---------- 工具函数 ----------
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function el(tag, attrs = {}, children = []) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") e.className = v;
      else if (k === "html") e.innerHTML = v;
      else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v);
    }
    for (const c of [].concat(children)) if (c != null) e.append(c);
    return e;
  }

  function highlight(code) {
    try { return window.hljs.highlight(code, { language: "python" }).value; } catch (e) { return esc(code); }
  }

  async function copyText(text, btn) {
    try {
      await navigator.clipboard.writeText(text);
    } catch (e) {
      const ta = el("textarea"); ta.value = text; document.body.append(ta); ta.select();
      document.execCommand("copy"); ta.remove();
    }
    if (btn) { const old = btn.textContent; btn.textContent = "已复制 ✓"; setTimeout(() => (btn.textContent = old), 1200); }
  }

  function lessonStatus(id) {
    const p = Store.getLesson(id);
    const n = (p.understand ? 1 : 0) + (p.mimic ? 1 : 0) + (p.challenge ? 1 : 0);
    return { n, done: n === 3, started: n > 0 };
  }

  // ---------- 目录 ----------
  function renderTOC() {
    const toc = $("#toc");
    toc.innerHTML = "";
    toc.append(el("a", { class: "toc-home", href: "#/" }, "🏠 学习总览"));
    toc.append(el("a", { class: "toc-home", href: "#/method" }, "🧭 学习方法 & 版本说明"));
    for (const unit of catalog.units) {
      const box = el("div", { class: "toc-unit" });
      const ready = unit.status === "ready";
      const doneCnt = unit.lessons.filter((l) => lessonStatus(l.id).done).length;
      box.append(el("div", { class: "toc-unit-title" }, [
        el("span", {}, unit.short + " " + unit.title),
        el("span", { class: "toc-count" }, ready ? `${doneCnt}/${unit.lessons.length}` : "规划中"),
      ]));
      for (const l of unit.lessons) {
        const st = lessonStatus(l.id);
        const dot = st.done ? "●" : st.started ? "◐" : "○";
        box.append(el("a", { class: "toc-lesson" + (st.done ? " done" : ""), href: "#/lesson/" + l.id, "data-id": l.id }, [
          el("span", { class: "dot" }, dot), el("span", {}, l.title),
        ]));
      }
      toc.append(box);
    }
    markActiveTOC();
  }

  function markActiveTOC() {
    const m = location.hash.match(/#\/lesson\/(.+)$/);
    document.querySelectorAll(".toc-lesson").forEach((a) => a.classList.toggle("active", !!m && a.dataset.id === m[1]));
  }

  // ---------- 首页 ----------
  function renderHome() {
    const all = lessonIndex.map((x) => x.lesson);
    const done = all.filter((l) => lessonStatus(l.id).done).length;
    const pct = all.length ? Math.round((done / all.length) * 100) : 0;
    const next = all.find((l) => !lessonStatus(l.id).done);

    app.innerHTML = `
      <section class="hero">
        <h1>金融 Python 实习生训练营</h1>
        <p class="sub">大数据 · 机器学习 · 量化 —— 对标金融机构实习生基础能力与面试高频考点。<br/>
        每节 1～2 小时，节奏：<b>先理解 → 再仿写 → 最后独立手写</b>。所有代码都能在浏览器里直接运行。</p>
        <div class="progress-wrap">
          <div class="progress-bar"><div style="width:${pct}%"></div></div>
          <div class="progress-text">总进度 ${done}/${all.length} 节（${pct}%）</div>
        </div>
        ${next ? `<a class="btn primary big" href="#/lesson/${next.id}">▶ 继续学习：${esc(next.title)}</a>` : `<p class="ok-text">🎉 首版课程已全部完成！去「学习方法」页看看下一步。</p>`}
      </section>
      <section class="units" id="unitCards"></section>
      <section class="card">
        <h2>📅 建议节奏（每天 1～2 小时）</h2>
        <ul>
          <li><b>第 1 周</b>：前置单元 5 节（清洗 + 因子 + 前视偏差），这是面试 coding 第一关。</li>
          <li><b>第 2 周</b>：单元 A 树模型 5 节；遇到 pandas 卡壳就回到前置单元复习（单元之间可以穿插）。</li>
          <li><b>第 3 周</b>：单元 B 回测与绩效 4 节；顺手把 A 的预测信号接进回测。</li>
          <li><b>第 4 周</b>：单元 C 金融大模型 RAG 原型 4 节；然后挑 3 个“手写挑战”限时重写一遍当模拟面试。</li>
        </ul>
        <p class="muted">每节课三个勾：🧠 理解（答对全部小问题自动打勾）· ✍️ 仿写（自己确认）· 🔥 手写（通过自动检查打勾）。</p>
      </section>
      <section class="card">
        <h2>💾 进度管理</h2>
        <p class="muted">进度只保存在当前浏览器（localStorage）。换电脑 / 清缓存前请先导出。</p>
        <div class="btn-row">
          <button class="btn" id="exportBtn">导出进度</button>
          <label class="btn">导入进度<input type="file" id="importFile" accept=".json" hidden /></label>
          <button class="btn danger" id="resetBtn">清空进度</button>
        </div>
      </section>`;

    const cards = $("#unitCards");
    for (const unit of catalog.units) {
      const ready = unit.status === "ready";
      const d = unit.lessons.filter((l) => lessonStatus(l.id).done).length;
      const first = unit.lessons.find((l) => !lessonStatus(l.id).done) || unit.lessons[0];
      cards.append(el("div", { class: "unit-card" + (ready ? "" : " planned") }, [
        el("div", { class: "unit-head" }, [
          el("span", { class: "badge" }, unit.short),
          el("span", { class: "prio prio-" + unit.priority }, unit.priorityLabel),
        ]),
        el("h3", {}, unit.title),
        el("p", { class: "muted" }, unit.desc),
        ready
          ? el("div", { class: "unit-foot" }, [
              el("span", { class: "muted" }, `${d}/${unit.lessons.length} 节完成 · 约 ${unit.lessons.reduce((s, l) => s + l.minutes, 0)} 分钟`),
              first ? el("a", { class: "btn small", href: "#/lesson/" + first.id }, d ? "继续" : "开始") : null,
            ])
          : el("div", { class: "unit-foot muted" }, "规划中，首版不实现"),
      ]));
    }

    $("#exportBtn").onclick = () => {
      const blob = new Blob([Store.exportJSON()], { type: "application/json" });
      const a = el("a", { href: URL.createObjectURL(blob), download: "finpylab-progress.json" });
      a.click();
    };
    $("#importFile").onchange = async (e) => {
      try { Store.importJSON(await e.target.files[0].text()); alert("导入成功"); route(); }
      catch (err) { alert("导入失败：" + err.message); }
    };
    $("#resetBtn").onclick = () => { if (confirm("确定清空所有进度、笔记和草稿？此操作不可撤销。")) { Store.reset(); route(); } };
  }

  // ---------- 学习方法页 ----------
  async function renderMethod() {
    const md = await fetch("content/method.md").then((r) => r.text());
    app.innerHTML = `<article class="lesson prose">${marked.parse(md)}</article>`;
  }

  // ---------- 课程页 ----------
  async function renderLesson(id) {
    const idx = lessonIndex.findIndex((x) => x.lesson.id === id);
    if (idx < 0) { app.innerHTML = `<div class="card">找不到这节课：${esc(id)}。<a href="#/">回首页</a></div>`; return; }
    const { unit, lesson } = lessonIndex[idx];

    const gate = Access.check(lesson);
    if (!gate.allowed) { app.innerHTML = `<div class="card">${esc(gate.reason || "暂无访问权限")}</div>`; return; }

    app.innerHTML = `<div class="loading">加载课程…</div>`;
    let md;
    try {
      const r = await fetch(lesson.file);
      if (!r.ok) throw new Error(r.status);
      md = await r.text();
    } catch (e) {
      app.innerHTML = `<div class="card">课程文件加载失败（${esc(lesson.file)}）。<br/>如果你是直接双击打开的 index.html，请改用本地服务器：<code>python -m http.server 8000</code></div>`;
      return;
    }

    // 解析 Markdown，特殊代码块先替换成占位符
    const blocks = [];
    const renderer = new marked.Renderer();
    const origCode = renderer.code.bind(renderer);
    renderer.code = function (code, info) {
      if (typeof code === "object") { info = code.lang; code = code.text; } // 兼容新版 marked
      const kind = (info || "").trim().split(/\s+/);
      const known = ["demo", "mimic", "challenge", "check", "solution"];
      if (kind[0] === "quiz") { blocks.push({ type: "quiz", code }); return `<div class="blk" data-i="${blocks.length - 1}"></div>`; }
      if (kind[0] === "python" && known.includes(kind[1])) {
        blocks.push({ type: kind[1], code: code.replace(/\s+$/, "") });
        return kind[1] === "check" ? "" : `<div class="blk" data-i="${blocks.length - 1}"></div>`;
      }
      return origCode.apply(this, arguments);
    };
    const bodyHTML = marked.parse(md, { renderer });

    const p = Store.getLesson(id);
    const prev = lessonIndex[idx - 1], next = lessonIndex[idx + 1];
    app.innerHTML = `
      <article class="lesson">
        <div class="crumb"><a href="#/">总览</a> / ${esc(unit.short)} ${esc(unit.title)}</div>
        <h1>${esc(lesson.title)}</h1>
        <div class="meta">
          <span>⏱ 约 ${lesson.minutes} 分钟</span>
          ${(lesson.tags || []).map((t) => `<span class="tag">${esc(t)}</span>`).join("")}
        </div>
        <div class="steps" id="steps"></div>
        <div class="prose" id="lessonBody">${bodyHTML}</div>
        <section class="card notes">
          <h3>📝 我的笔记 / 面试复述稿</h3>
          <textarea id="noteBox" placeholder="用自己的话写下：这节课解决什么问题？面试官问起来我怎么用 3 句话讲清楚？"></textarea>
        </section>
        <nav class="pager">
          ${prev ? `<a class="btn" href="#/lesson/${prev.lesson.id}">← ${esc(prev.lesson.title)}</a>` : "<span></span>"}
          ${next ? `<a class="btn primary" href="#/lesson/${next.lesson.id}">${esc(next.lesson.title)} →</a>` : `<a class="btn" href="#/">回到总览</a>`}
        </nav>
      </article>`;

    renderSteps(id);
    const noteBox = $("#noteBox");
    noteBox.value = Store.getNote(id);
    noteBox.oninput = () => Store.setNote(id, noteBox.value);

    // 把 check / solution 挂到前一个 challenge 上
    let lastChallenge = null;
    blocks.forEach((b) => {
      if (b.type === "challenge") lastChallenge = b;
      if (b.type === "check" && lastChallenge) lastChallenge.check = b.code;
    });

    const quizState = { total: blocks.filter((b) => b.type === "quiz").length, correct: new Set() };
    let counters = {};
    document.querySelectorAll("#lessonBody .blk").forEach((holder) => {
      const b = blocks[+holder.dataset.i];
      counters[b.type] = (counters[b.type] || 0) + 1;
      const key = `${id}#${b.type}-${counters[b.type]}`;
      const node = {
        demo: () => demoBlock(b),
        mimic: () => editorBlock(b, key, id, "mimic"),
        challenge: () => editorBlock(b, key, id, "challenge"),
        solution: () => solutionBlock(b),
        quiz: () => quizBlock(b, key, id, quizState),
      }[b.type]();
      holder.replaceWith(node);
    });
    window.scrollTo(0, 0);
  }

  function renderSteps(id) {
    const p = Store.getLesson(id);
    const box = $("#steps");
    if (!box) return;
    box.innerHTML = "";
    const defs = [
      ["understand", "🧠 理解", "答对本节所有理解小问题后自动打勾"],
      ["mimic", "✍️ 仿写", "完成仿写练习后点击打勾"],
      ["challenge", "🔥 手写", "手写挑战通过自动检查后自动打勾"],
    ];
    for (const [k, label, tip] of defs) {
      box.append(el("button", {
        class: "step" + (p[k] ? " on" : ""), title: tip + "（也可以手动点击切换）",
        onclick: () => { Store.setStep(id, k, !Store.getLesson(id)[k]); renderSteps(id); renderTOC(); },
      }, (p[k] ? "✅ " : "⬜ ") + label));
    }
  }

  function setStep(id, k) {
    if (!Store.getLesson(id)[k]) { Store.setStep(id, k, true); renderSteps(id); renderTOC(); }
  }

  // ---------- 代码块组件 ----------
  function outputArea() { return el("div", { class: "output", hidden: "" }); }

  function showResult(out, res, extraOk) {
    out.hidden = false;
    out.innerHTML = "";
    if (res.stdout) out.append(el("pre", { class: "stdout" }, res.stdout));
    (res.html || []).forEach((h) => out.append(el("div", { class: "table-wrap", html: h })));
    (res.images || []).forEach((b64) => out.append(el("img", { class: "plot", src: "data:image/png;base64," + b64, alt: "图表输出" })));
    if (res.error) out.append(el("pre", { class: "stderr" }, res.error));
    if (!res.stdout && !res.error && !(res.html || []).length && !(res.images || []).length) out.append(el("div", { class: "muted" }, "（运行完成，没有输出。用 print() 或 show(df) 查看结果）"));
    if (extraOk) out.prepend(extraOk);
  }

  async function runInto(code, out, btn) {
    const old = btn.textContent;
    btn.disabled = true; btn.textContent = "⏳ 运行中…";
    out.hidden = false; out.innerHTML = `<div class="muted">首次运行需要下载 Python 环境，请稍候…</div>`;
    try { const res = await PyRunner.run(code); showResult(out, res); return res; }
    catch (e) { showResult(out, { error: String(e) }); return { error: String(e) }; }
    finally { btn.disabled = false; btn.textContent = old; }
  }

  function demoBlock(b) {
    const out = outputArea();
    const runBtn = el("button", { class: "btn small primary" }, "▶ 运行");
    runBtn.onclick = () => runInto(b.code, out, runBtn);
    return el("div", { class: "code-card demo" }, [
      el("div", { class: "code-head" }, [
        el("span", { class: "code-title" }, "📖 示例代码 · 先读懂每一行"),
        el("span", { class: "btn-row" }, [el("button", { class: "btn small", onclick: (e) => copyText(b.code, e.target) }, "复制"), runBtn]),
      ]),
      el("pre", { class: "code" }, el("code", { class: "hljs language-python", html: highlight(b.code) })),
      out,
    ]);
  }

  function makeEditor(initial) {
    const ta = el("textarea", { class: "editor", spellcheck: "false", autocapitalize: "off", autocomplete: "off" });
    ta.value = initial;
    const fit = () => { ta.style.height = "auto"; ta.style.height = Math.max(120, ta.scrollHeight + 4) + "px"; };
    ta.addEventListener("input", fit);
    ta.addEventListener("keydown", (e) => {
      if (e.key === "Tab") {
        e.preventDefault();
        const s = ta.selectionStart, t = ta.selectionEnd;
        ta.value = ta.value.slice(0, s) + "    " + ta.value.slice(t);
        ta.selectionStart = ta.selectionEnd = s + 4;
        ta.dispatchEvent(new Event("input"));
      }
    });
    setTimeout(fit, 0);
    return ta;
  }

  function editorBlock(b, key, lessonId, kind) {
    const isCh = kind === "challenge";
    const ta = makeEditor(Store.getDraft(key) ?? b.code);
    ta.addEventListener("input", () => Store.setDraft(key, ta.value));
    const out = outputArea();
    const runBtn = el("button", { class: "btn small primary" }, "▶ 运行");
    runBtn.onclick = () => runInto(ta.value, out, runBtn);
    ta.addEventListener("keydown", (e) => { if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); (checkBtn || runBtn).click(); } });

    let checkBtn = null;
    if (isCh && b.check) {
      checkBtn = el("button", { class: "btn small accent" }, "🧪 提交检查");
      checkBtn.onclick = async () => {
        const res = await runInto(ta.value + "\n\n# ===== 自动检查 =====\n" + b.check, out, checkBtn);
        if (!res.error) {
          setStep(lessonId, "challenge");
          out.prepend(el("div", { class: "banner ok" }, "🎉 通过全部检查！试着关掉参考答案、隔天再从空白重写一次。"));
        } else {
          out.prepend(el("div", { class: "banner err" }, "❌ 还没通过：看下面报错里的 AssertionError 提示，改完再提交。"));
        }
      };
    }
    const resetBtn = el("button", { class: "btn small", onclick: () => { if (confirm("恢复成初始代码？你的修改会丢失。")) { ta.value = b.code; Store.clearDraft(key); ta.dispatchEvent(new Event("input")); } } }, "重置");
    const copyBtn = el("button", { class: "btn small", onclick: (e) => copyText(ta.value, e.target) }, "复制");
    const doneBtn = !isCh ? el("button", { class: "btn small", onclick: () => setStep(lessonId, "mimic") }, "✅ 我已完成仿写") : null;

    return el("div", { class: "code-card " + kind }, [
      el("div", { class: "code-head" }, [
        el("span", { class: "code-title" }, isCh ? "🔥 手写挑战 · 尽量不看答案独立完成" : "✍️ 仿写练习 · 按注释要求修改后运行"),
        el("span", { class: "btn-row" }, [copyBtn, resetBtn, doneBtn, runBtn, checkBtn]),
      ]),
      ta,
      el("div", { class: "hint muted" }, "提示：Tab 缩进 · Ctrl/⌘+Enter " + (checkBtn ? "提交检查" : "运行") + " · 修改会自动保存为草稿"),
      out,
    ]);
  }

  function solutionBlock(b) {
    return el("details", { class: "solution" }, [
      el("summary", {}, "👀 参考答案（先自己写，卡住超过 15 分钟再看）"),
      el("div", { class: "code-head" }, [el("span"), el("button", { class: "btn small", onclick: (e) => copyText(b.code, e.target) }, "复制")]),
      el("pre", { class: "code" }, el("code", { class: "hljs language-python", html: highlight(b.code) })),
    ]);
  }

  function quizBlock(b, key, lessonId, state) {
    let q;
    try { q = JSON.parse(b.code); } catch (e) { return el("div", { class: "banner err" }, "quiz 块 JSON 格式错误：" + e.message); }
    const fb = el("div", { class: "quiz-fb", hidden: "" });
    const opts = el("div", { class: "quiz-opts" });
    q.options.forEach((text, i) => {
      opts.append(el("button", {
        class: "quiz-opt",
        onclick: (e) => {
          opts.querySelectorAll(".quiz-opt").forEach((x) => x.classList.remove("right", "wrong"));
          const right = i === q.answer;
          e.currentTarget.classList.add(right ? "right" : "wrong");
          fb.hidden = false;
          fb.className = "quiz-fb " + (right ? "ok" : "err");
          fb.innerHTML = (right ? "✅ 正确。" : "❌ 再想想。") + (right && q.explain ? " " + marked.parseInline(q.explain) : "");
          if (right) { state.correct.add(key); if (state.correct.size >= state.total) setStep(lessonId, "understand"); }
        },
      }, String.fromCharCode(65 + i) + ". " + text));
    });
    return el("div", { class: "quiz" }, [
      el("div", { class: "quiz-q", html: "🧠 <b>理解验证</b>：" + marked.parseInline(q.q) }), opts, fb,
    ]);
  }

  // ---------- 路由 ----------
  async function route() {
    const h = location.hash || "#/";
    document.body.classList.remove("nav-open");
    const m = h.match(/^#\/lesson\/(.+)$/);
    if (m) await renderLesson(decodeURIComponent(m[1]));
    else if (h === "#/method") await renderMethod();
    else renderHome();
    markActiveTOC();
  }

  async function init() {
    $("#menuBtn").onclick = () => document.body.classList.toggle("nav-open");
    try {
      catalog = await fetch(cfg.catalogUrl).then((r) => r.json());
    } catch (e) {
      app.innerHTML = `<div class="card"><h2>无法加载课程目录</h2><p>请用本地服务器打开（不要直接双击 index.html）：</p><pre>python -m http.server 8000</pre><p>然后访问 <code>http://localhost:8000</code></p></div>`;
      $("#toc").textContent = "";
      return;
    }
    lessonIndex = catalog.units.filter((u) => u.status === "ready").flatMap((u) => u.lessons.map((l) => ({ unit: u, lesson: l })));
    renderTOC();
    window.addEventListener("hashchange", route);
    route();
  }

  init();
})();
