/**
 * FinPy Lab 主程序 v0.2 —— 分步式学习界面
 * ------------------------------------------------------------
 * 课程 Markdown 自动拆分为“步骤卡片”：
 *   - 每个 `## 二级标题` 开始一个新步骤；较长小节里的 `### 三级标题` 再拆成独立步骤
 *   - 同一大节里的 ```quiz 题目统一收进紧随其后的「随堂小测」步骤
 *   - 最后一步点「已掌握」后进入本节回顾；整章学完时展示本章回顾
 *
 * 课程 Markdown 中的特殊代码块（与 v0.1 完全兼容）：
 *   ```python demo | mimic | challenge | check | solution      ```quiz {JSON}
 *   quiz 可选字段 "code"：在题干下方展示一段代码（用于“预测输出”类题目）
 *
 * 进度（通过 window.Store，键名都存在 lessons[id] 下）：
 *   mastered: [已掌握的步骤序号]  nSteps: 步骤总数  pos: 上次停留的步骤  completed: 是否完成
 *   understand / mimic / challenge: 三项练习记录（沿用 v0.1）
 */
(function () {
  const cfg = window.APP_CONFIG;
  const $ = (sel, root = document) => root.querySelector(sel);
  const app = $("#app");
  let catalog = null;
  let lessonIndex = [];            // [{unit, lesson}]
  const openUnits = new Set();     // 侧边栏展开的单元
  const mdCache = {};              // 课程 Markdown 缓存
  let view = null;                 // 当前课程页的状态
  let navigating = false;

  document.getElementById("siteName").textContent = cfg.siteName;

  // ---------------------------------------------------------------- 小工具
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const inlineCode = (s) => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>");
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  function el(tag, attrs = {}, children = []) {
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

  const ICON = {
    check: '<svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    checkLg: '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    chev: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg>',
    left: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6"/></svg>',
    right: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg>',
    copy: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>',
    play: '<svg width="10" height="10" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg>',
    reset: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>',
    flask: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6M10 3v6L4.5 19A1.5 1.5 0 0 0 6 21h12a1.5 1.5 0 0 0 1.5-2L14 9V3"/></svg>',
    home: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/></svg>',
    compass: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/></svg>',
    book: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/></svg>',
  };
  const svg = (name) => el("span", { class: "ico", html: ICON[name] });

  async function copyText(text, btn) {
    try { await navigator.clipboard.writeText(text); }
    catch (e) { const ta = el("textarea"); ta.value = text; document.body.append(ta); ta.select(); document.execCommand("copy"); ta.remove(); }
    if (!btn) return;
    const label = btn.querySelector(".lbl");
    btn.classList.add("copied");
    if (label) label.textContent = "已复制 ✓";
    clearTimeout(btn._t);
    btn._t = setTimeout(() => { btn.classList.remove("copied"); if (label) label.textContent = "复制"; }, 1400);
  }

  function setTopProgress(ratio) {
    const bar = $("#topProgress");
    bar.style.width = Math.max(0, Math.min(1, ratio)) * 100 + "%";
    bar.classList.toggle("full", ratio >= 1);
  }

  // ---------------------------------------------------------------- 进度
  function lessonState(id) {
    const p = Store.getLesson(id);
    const mastered = p.mastered || [];
    const legacyDone = p.understand && p.mimic && p.challenge;
    const done = !!(p.completed || (p.nSteps > 0 && mastered.length >= p.nSteps) || legacyDone);
    const started = done || mastered.length > 0 || p.understand || p.mimic || p.challenge || p.visited;
    return { done, started: !!started, mastered, nSteps: p.nSteps || 0, pos: p.pos || 0 };
  }
  const unitDone = (unit) => unit.lessons.filter((l) => lessonState(l.id).done).length;

  // ---------------------------------------------------------------- 侧边栏
  function renderTOC(justDone) {
    const toc = $("#toc");
    toc.innerHTML = "";
    const h = location.hash;
    toc.append(
      el("a", { class: "nav-link" + (h === "" || h === "#/" ? " active" : ""), href: "#/" }, [svg("home"), "学习总览"]),
      el("a", { class: "nav-link" + (h === "#/method" ? " active" : ""), href: "#/method" }, [svg("compass"), "学习方法与版本说明"]),
      el("div", { class: "toc-sep" })
    );
    const activeId = view && view.lesson.id;
    for (const unit of catalog.units) {
      const ready = unit.status === "ready";
      const d = unitDone(unit);
      const isOpen = openUnits.has(unit.id);
      const box = el("div", { class: "toc-unit" + (isOpen ? " open" : "") });
      const head = el("button", { class: "toc-unit-head", "aria-expanded": String(isOpen) }, [
        el("span", { class: "chev", html: ICON.chev }),
        el("span", { class: "toc-unit-name", html: `<small>${esc(unit.short)}</small>${esc(unit.title)}` }),
        el("span", { class: "toc-count" + (ready && d === unit.lessons.length ? " all" : "") }, ready ? `${d}/${unit.lessons.length}` : "规划中"),
      ]);
      head.onclick = () => {
        openUnits.has(unit.id) ? openUnits.delete(unit.id) : openUnits.add(unit.id);
        box.classList.toggle("open");
        head.setAttribute("aria-expanded", String(box.classList.contains("open")));
      };
      const inner = el("div");
      for (const l of unit.lessons) {
        const st = lessonState(l.id);
        const cls = ["toc-lesson", st.done ? "done" : st.started ? "progress" : "", l.id === activeId ? "active" : "", l.id === justDone ? "just-done" : ""].join(" ");
        inner.append(el("a", { class: cls, href: "#/lesson/" + l.id, "data-id": l.id }, [
          el("span", { class: "st", html: st.done ? `<span class="chk">${ICON.check}</span>` : '<span class="ring"></span>' }),
          el("span", { class: "t" }, l.title),
        ]));
      }
      if (!unit.lessons.length) inner.append(el("div", { class: "toc-planned" }, "首版暂未开放，见 ROADMAP"));
      box.append(head, el("div", { class: "toc-lessons" }, inner));
      toc.append(box);
    }
  }

  function closeNav() { document.body.classList.remove("nav-open"); }

  // ---------------------------------------------------------------- 首页
  function ringSVG(ratio) {
    const r = 20, c = 2 * Math.PI * r;
    return `<svg class="ring-progress" width="52" height="52" viewBox="0 0 52 52">
      <circle cx="26" cy="26" r="${r}" fill="none" stroke="var(--line)" stroke-width="4"/>
      <circle cx="26" cy="26" r="${r}" fill="none" stroke="${ratio >= 1 ? "var(--ok)" : "var(--brand)"}" stroke-width="4" stroke-linecap="round"
        stroke-dasharray="${c}" stroke-dashoffset="${c * (1 - ratio)}" transform="rotate(-90 26 26)" style="transition:stroke-dashoffset .8s var(--ease)"/>
      <text x="26" y="30" text-anchor="middle" font-size="12" font-weight="600" fill="var(--heading)" font-family="var(--font)">${Math.round(ratio * 100)}%</text></svg>`;
  }

  function renderHome() {
    view = null;
    $("#crumb").innerHTML = "";
    const all = lessonIndex.map((x) => x.lesson);
    const done = all.filter((l) => lessonState(l.id).done).length;
    const ratio = all.length ? done / all.length : 0;
    setTopProgress(ratio);
    const next = lessonIndex.find((x) => !lessonState(x.lesson.id).done);

    app.innerHTML = "";
    const home = el("div", { class: "home" });
    const hero = el("section", { class: "hero" }, [
      el("div", { class: "eyebrow" }, "FinPy Lab · 金融 Python 训练营"),
      el("h1", {}, "从零到通过金融机构实习面试"),
      el("p", {}, "大数据 · 机器学习 · 量化。每节 1～2 小时，拆成几张小卡片：先理解，再仿写，最后独立手写。所有代码都能在浏览器里直接运行。"),
    ]);
    const cont = el("div", { class: "continue", html: ringSVG(ratio) });
    cont.append(
      el("div", { class: "info" }, next
        ? [el("small", {}, `已完成 ${done} / ${all.length} 节 · ${next.unit.short}`), el("div", {}, next.lesson.title)]
        : [el("small", {}, `已完成全部 ${all.length} 节`), el("div", {}, "首版课程全部完成，去「学习方法」看看下一步")]),
      next ? el("a", { class: "btn primary lg", href: "#/lesson/" + next.lesson.id }, [lessonState(next.lesson.id).started ? "继续学习" : "开始学习", svg("right")]) : null
    );
    hero.append(cont);
    home.append(hero);

    home.append(el("div", { class: "section-title" }, "学习路径"));
    const grid = el("div", { class: "units" });
    for (const unit of catalog.units) {
      const ready = unit.status === "ready";
      const d = ready ? unitDone(unit) : 0;
      const n = unit.lessons.length;
      const target = unit.lessons.find((l) => !lessonState(l.id).done) || unit.lessons[0];
      const mins = unit.lessons.reduce((s, l) => s + l.minutes, 0);
      const card = el(ready ? "a" : "div", { class: "unit-card" + (ready ? "" : " planned"), href: ready && target ? "#/lesson/" + target.id : null }, [
        el("div", { class: "u-head" }, [el("span", { class: "u-no" }, unit.short), el("span", { class: "u-prio" }, unit.priorityLabel)]),
        el("h3", {}, unit.title),
        el("p", {}, unit.desc),
        ready ? el("div", { class: "mini-bar", html: `<div class="${d === n ? "full" : ""}" style="width:${n ? (d / n) * 100 : 0}%"></div>` }) : null,
        el("div", { class: "u-foot" }, ready ? [el("span", {}, `${d} / ${n} 节`), el("span", {}, `约 ${Math.round(mins / 6) / 10} 小时`)] : [el("span", {}, "后续迭代")]),
      ]);
      grid.append(card);
    }
    home.append(grid);

    home.append(el("div", { class: "section-title" }, "建议节奏 · 每天 1～2 小时"));
    home.append(el("div", { class: "card" }, [
      el("ul", { class: "plan", html: `
        <li><b>第 0 周</b><span>基础单元：代码的读法与符号、变量、判断、循环、list/dict、函数，全部在网页里完成，零基础约 4～7 天；本地环境（00-7）是选做。</span></li>
        <li><b>第 1 周</b><span>前置单元 5 节：清洗、对齐、因子、前视偏差——面试 coding 第一关。</span></li>
        <li><b>第 2 周</b><span>单元 A 树模型 5 节；Pandas 卡壳就回到前置或基础单元复习。</span></li>
        <li><b>第 3 周</b><span>单元 B 回测与绩效 4 节。</span></li>
        <li><b>第 4 周</b><span>单元 C 大模型 RAG 原型 4 节；之后挑 3 个手写挑战限时重写，当作模拟面试。</span></li>` }),
    ]));

    home.append(el("div", { class: "section-title" }, "进度管理"));
    const io = el("div", { class: "card" }, [
      el("p", { class: "muted", style: "margin:0 0 14px" }, "进度、笔记和代码草稿只保存在当前浏览器中。更换设备或网址前，请先导出。"),
      el("div", { class: "btn-row" }, [
        el("button", { class: "btn", onclick: () => {
          const a = el("a", { href: URL.createObjectURL(new Blob([Store.exportJSON()], { type: "application/json" })), download: "finpylab-progress.json" });
          a.click();
        } }, "导出进度"),
        el("label", { class: "btn" }, ["导入进度", el("input", { type: "file", accept: ".json", hidden: true, onchange: async (e) => {
          try { Store.importJSON(await e.target.files[0].text()); renderTOC(); renderHome(); }
          catch (err) { alert("导入失败：" + err.message); }
        } })]),
        el("button", { class: "btn ghost danger", onclick: () => { if (confirm("确定清空所有进度、笔记和草稿？此操作不可撤销。")) { Store.reset(); renderTOC(); renderHome(); } } }, "清空进度"),
      ]),
    ]);
    home.append(io);
    app.append(home);
  }

  // ---------------------------------------------------------------- 学习方法页
  async function renderMethod() {
    view = null;
    $("#crumb").innerHTML = "<b>学习方法与版本说明</b>";
    setTopProgress(0);
    const md = await fetchText("content/method.md");
    app.innerHTML = "";
    app.append(el("div", { class: "lesson" }, el("div", { class: "step-card" }, el("div", { class: "prose", html: marked.parse(md) }))));
  }

  async function fetchText(url) {
    if (mdCache[url]) return mdCache[url];
    const r = await fetch(url);
    if (!r.ok) throw new Error(r.status);
    return (mdCache[url] = await r.text());
  }

  // ---------------------------------------------------------------- 把 Markdown 拆成步骤
  const KINDS = [[/理解/, "核心概念"], [/仿写/, "仿写练习"], [/手写/, "手写挑战"], [/面试/, "面试高频"], [/小结|衔接/, "本节小结"], [/选做|本地/, "选做"]];
  const kindOf = (title, fallback) => (KINDS.find(([re]) => re.test(title)) || [null, fallback || "学习"])[1];
  const cleanTitle = (t) => t.replace(/^\d+\.\s*/, "").replace(/\*\*/g, "");
  const plain = (t) => t.replace(/`/g, "");
  const isSpecial = (t) => t.type === "code" && (/^quiz\b/.test(t.lang || "") || /^python\s+(demo|mimic|challenge|check|solution)\b/.test(t.lang || ""));
  const hasBody = (s) => s.tokens.some((t) => t.type !== "space");

  function splitSteps(md) {
    const tokens = marked.lexer(md);
    const links = tokens.links;
    // 预处理：给代码块编号（与 v0.1 的草稿键一致），把 check 挂到前一个 challenge
    const counters = {};
    let lastChallenge = null;
    for (const t of tokens) {
      if (t.type !== "code" || !isSpecial(t)) continue;
      const kind = /^quiz/.test(t.lang) ? "quiz" : t.lang.split(/\s+/)[1];
      t._kind = kind;
      if (kind === "check") { if (lastChallenge) lastChallenge._check = t.text; continue; }
      counters[kind] = (counters[kind] || 0) + 1;
      t._n = counters[kind];
      if (kind === "challenge") lastChallenge = t;
    }

    const steps = [];
    const intro = [];
    let cur = null, section = null, quizzes = [];
    const flushQuiz = () => {
      if (quizzes.length) steps.push({ title: "随堂小测", kind: "随堂小测", tokens: quizzes });
      quizzes = [];
    };
    for (const t of tokens) {
      if (t.type === "heading" && t.depth === 2) {
        flushQuiz();
        section = cleanTitle(t.text);
        cur = { title: section, kind: kindOf(section), tokens: [] };
        steps.push(cur);
        continue;
      }
      if (t.type === "heading" && t.depth === 3 && cur && hasBody(cur)) {
        cur = { title: cleanTitle(t.text), kind: cur.kind, tokens: [] };
        steps.push(cur);
        continue;
      }
      if (t._kind === "quiz") { quizzes.push(t); continue; }
      (cur ? cur.tokens : intro).push(t);
    }
    flushQuiz();
    if (!steps.length) steps.push({ title: "内容", kind: "学习", tokens: [] });
    if (intro.some((t) => t.type !== "space")) steps[0].tokens = intro.concat(steps[0].tokens);
    // 本节目标（第一段 🎯 引用）用于回顾卡片
    const m = md.match(/^>\s*🎯\s*\*\*本节目标\*\*[:：]\s*(.+)$/m);
    return { steps, links, goal: m ? m[1].trim() : "" };
  }

  function renderTokens(toks, links, ctx) {
    const frag = document.createDocumentFragment();
    let buf = [];
    const flush = () => {
      if (!buf.length) return;
      buf.links = links;
      const div = el("div", { html: marked.parser(buf) });
      while (div.firstChild) frag.append(div.firstChild);
      buf = [];
    };
    for (const t of toks) {
      if (t.type === "code" && t._kind) {
        flush();
        if (t._kind === "check") continue;
        const node = { demo: demoBlock, mimic: editorBlock, challenge: editorBlock, solution: solutionBlock, quiz: quizBlock }[t._kind](t, ctx);
        if (node) frag.append(node);
      } else buf.push(t);
    }
    flush();
    return frag;
  }

  // ---------------------------------------------------------------- 课程页
  async function renderLesson(id, stepArg) {
    const idx = lessonIndex.findIndex((x) => x.lesson.id === id);
    if (idx < 0) { app.innerHTML = ""; app.append(el("div", { class: "lesson card" }, ["找不到这节课。", el("a", { href: "#/" }, "回到总览")])); return; }
    const { unit, lesson } = lessonIndex[idx];
    const gate = Access.check(lesson);
    if (!gate.allowed) { app.innerHTML = `<div class="lesson card">${esc(gate.reason || "暂无访问权限")}</div>`; return; }

    openUnits.add(unit.id);
    $("#crumb").innerHTML = `${esc(unit.short)} · ${esc(unit.title)} / <b>${esc(lesson.title)}</b>`;

    // 同一节课内切换步骤：不重建页面
    if (view && view.lesson.id === id) { goStep(resolveStep(stepArg), "jump"); renderTOC(); return; }

    app.innerHTML = `<div class="loading">加载课程…</div>`;
    let md;
    try { md = await fetchText(lesson.file); }
    catch (e) {
      app.innerHTML = "";
      app.append(el("div", { class: "lesson card", html: `课程文件加载失败（${esc(lesson.file)}）。<br/>如果你是直接双击打开的 index.html，请改用本地服务器：<code>python -m http.server 8000</code>，或使用 GitHub Pages 网址。` }));
      return;
    }

    const { steps, links, goal } = splitSteps(md);
    Store.setStep(id, "nSteps", steps.length);
    if (!Store.getLesson(id).visited) Store.setStep(id, "visited", true);

    const quizState = { total: steps.reduce((s, st) => s + st.tokens.filter((t) => t._kind === "quiz").length, 0), correct: new Set() };
    const ctx = { lessonId: id, quizState };
    view = { unit, lesson, idx, steps, goal, cur: -1, els: [], ctx };

    // 头部
    const head = el("header", { class: "lesson-head" }, [
      el("div", { class: "eyebrow" }, `${unit.short} · ${unit.title}`),
      el("h1", {}, lesson.title),
      el("div", { class: "lesson-meta" }, [
        el("span", {}, `约 ${lesson.minutes} 分钟`), el("span", { class: "sep" }), el("span", {}, `${steps.length} 个步骤`),
        el("span", { class: "sep" }),
        el("span", { id: "practiceChips", class: "btn-row" }),
      ]),
      el("ol", { class: "stepper", id: "stepper" }),
      el("div", { class: "stepper-label" }, [el("span", { id: "stepPos" }), el("span", { id: "stepDone" })]),
    ]);

    const stage = el("div", { id: "stage" });
    const prevBtn = el("button", { class: "btn ghost", id: "prevBtn", onclick: () => goStep(view.cur - 1, "prev") }, [svg("left"), "上一步"]);
    const nextBtn = el("button", { class: "btn primary master", id: "nextBtn", onclick: masterAndNext });
    const nav = el("nav", { class: "step-nav" }, [prevBtn, el("span", { class: "hint-keys", html: "<kbd>←</kbd> <kbd>→</kbd> 切换步骤" }), nextBtn]);

    app.innerHTML = "";
    app.append(el("article", { class: "lesson" }, [head, stage, nav]));

    // 预先构建每一步（保留运行输出、答题状态）
    steps.forEach((st, i) => {
      const card = el("section", { class: "step-card", hidden: true, "data-step": i });
      const showKind = st.kind !== st.title;
      card.append(
        el("div", { class: "step-kicker" }, [el("span", { class: "kind" }, showKind ? st.kind : `第 ${i + 1} 步`)]),
        el("h2", { html: inlineCode(st.title) }),
        el("div", { class: "prose" }, renderTokens(st.tokens, links, ctx))
      );
      stage.append(card);
      view.els.push(card);
    });
    view.doneEl = el("section", { class: "step-card done-card", hidden: true });
    stage.append(view.doneEl);

    renderChips();
    renderStepper();
    renderTOC();
    goStep(resolveStep(stepArg), "jump");
  }

  function resolveStep(stepArg) {
    const n = view.steps.length;
    if (stepArg === "done") return n;
    const k = parseInt(stepArg, 10);
    if (k >= 1 && k <= n) return k - 1;
    const st = lessonState(view.lesson.id);
    return st.done && st.pos >= n ? n : Math.min(st.pos || 0, n - 1);
  }

  function renderChips() {
    const box = $("#practiceChips");
    if (!box || !view) return;
    const p = Store.getLesson(view.lesson.id);
    box.innerHTML = "";
    for (const [k, label, tip] of [["understand", "理解", "答对本节全部随堂小测后自动点亮"], ["mimic", "仿写", "完成仿写后点亮"], ["challenge", "手写", "手写挑战通过自动检查后点亮"]]) {
      box.append(el("button", { class: "chip" + (p[k] ? " on" : ""), title: tip + "（可手动切换）",
        onclick: () => { Store.setStep(view.lesson.id, k, !Store.getLesson(view.lesson.id)[k]); renderChips(); } },
        [p[k] ? el("span", { html: ICON.check }) : null, label]));
    }
  }

  function setPractice(k) {
    if (!view || Store.getLesson(view.lesson.id)[k]) return;
    Store.setStep(view.lesson.id, k, true);
    renderChips();
  }

  function renderStepper() {
    const ol = $("#stepper");
    if (!ol || !view) return;
    const st = lessonState(view.lesson.id);
    const n = view.steps.length;
    ol.innerHTML = "";
    view.steps.forEach((s, i) => {
      const li = el("li", { class: [st.mastered.includes(i) ? "done" : "", i === view.cur ? "current" : ""].join(" ") });
      li.append(el("button", { title: `${i + 1}. ${plain(s.title)}`, "aria-label": `第 ${i + 1} 步：${plain(s.title)}`, onclick: () => goStep(i, i > view.cur ? "next" : "prev") }, el("span")));
      ol.append(li);
    });
    const m = st.mastered.filter((i) => i < n).length;
    $("#stepPos").textContent = view.cur >= n ? "本节回顾" : `步骤 ${view.cur + 1} / ${n} · ${view.steps[view.cur] ? plain(view.steps[view.cur].title) : ""}`;
    $("#stepDone").textContent = `已掌握 ${m} / ${n}`;
    setTopProgress(m / n);
  }

  function updateNav() {
    const n = view.steps.length;
    const prevBtn = $("#prevBtn"), nextBtn = $("#nextBtn");
    prevBtn.disabled = view.cur <= 0;
    const mastered = lessonState(view.lesson.id).mastered.includes(view.cur);
    nextBtn.classList.remove("pressed");
    nextBtn.classList.toggle("mastered", mastered);
    nextBtn.hidden = view.cur >= n;
    nextBtn.innerHTML = "";
    if (view.cur === n - 1) nextBtn.append(mastered ? "查看本节回顾" : "已掌握，完成本节", svg("right"));
    else nextBtn.append(mastered ? "继续" : "已掌握，继续", svg("right"));
  }

  function goStep(i, dir) {
    if (!view) return;
    const n = view.steps.length;
    i = Math.max(0, Math.min(n, i));
    const prev = view.cur;
    view.cur = i;
    const all = view.els.concat(view.doneEl);
    all.forEach((e, k) => { e.hidden = k !== i; e.classList.remove("enter-next", "enter-prev"); });
    const target = all[i];
    if (i === n) buildDoneCard();
    if (prev !== -1 && dir !== "none") { void target.offsetWidth; target.classList.add(i >= prev ? "enter-next" : "enter-prev"); }
    Store.setStep(view.lesson.id, "pos", i);
    history.replaceState(null, "", `#/lesson/${view.lesson.id}/${i === n ? "done" : i + 1}`);
    renderStepper();
    updateNav();
    if (prev !== -1) {
      const top = $(".lesson").getBoundingClientRect().top + window.scrollY - 70;
      if (window.scrollY > top) window.scrollTo({ top, behavior: "smooth" });
    }
  }

  async function masterAndNext() {
    if (!view || navigating) return;
    const id = view.lesson.id;
    const n = view.steps.length;
    const btn = $("#nextBtn");
    const st = lessonState(id);
    if (!st.mastered.includes(view.cur)) {
      navigating = true;
      const wasDone = st.done;
      const mastered = st.mastered.concat(view.cur).filter((v, k, a) => a.indexOf(v) === k && v < n);
      Store.setStep(id, "mastered", mastered);
      const nowDone = mastered.length >= n;
      if (nowDone) Store.setStep(id, "completed", true);
      btn.classList.add("pressed");
      btn.innerHTML = "";
      btn.append(el("span", { class: "ico", html: ICON.check.replace('width="10" height="10"', 'width="14" height="14"') }), "已掌握");
      renderStepper();
      renderTOC(nowDone && !wasDone ? id : null);
      await sleep(380);
      navigating = false;
    }
    goStep(view.cur + 1, "next");
  }

  // ---------------------------------------------------------------- 完成态
  async function buildDoneCard() {
    const { unit, lesson, steps, goal, idx } = view;
    const box = view.doneEl;
    box.innerHTML = "";
    const st = lessonState(lesson.id);
    const allMastered = st.mastered.length >= steps.length;
    const unitComplete = unit.lessons.every((l) => lessonState(l.id).done);
    const next = lessonIndex[idx + 1];
    const nextUnitFirst = lessonIndex.find((x, k) => k > idx && x.unit.id !== unit.id);
    setTopProgress(allMastered ? 1 : st.mastered.length / steps.length);

    if (unitComplete) {
      // ---- 本章回顾 ----
      const goals = await Promise.all(unit.lessons.map(async (l) => {
        try { const m = (await fetchText(l.file)).match(/^>\s*🎯\s*\*\*本节目标\*\*[:：]\s*(.+)$/m); return m ? m[1] : ""; } catch (e) { return ""; }
      }));
      box.append(
        el("div", { class: "done-hero" }, [
          el("div", { class: "done-badge", html: ICON.checkLg }),
          el("div", {}, [el("h2", {}, `本章完成 · ${unit.title}`), el("p", {}, `${unit.lessons.length} 节全部掌握。回顾一下这一章你学会了什么：`)]),
        ]),
        el("ul", { class: "recap" }, unit.lessons.map((l, k) => el("li", { style: `animation-delay:${k * 60}ms` }, [
          el("span", { class: "chk", html: ICON.check }),
          el("div", {}, [el("div", {}, l.title), el("small", { html: marked.parseInline(goals[k] || "") })]),
        ])))
      );
    } else {
      // ---- 本节回顾 ----
      box.append(
        el("div", { class: "done-hero" }, [
          el("div", { class: "done-badge", html: ICON.checkLg }),
          el("div", {}, [el("h2", {}, allMastered ? "本节完成" : "本节回顾"),
            el("p", {}, allMastered ? "每一步都已掌握。花一分钟用自己的话复述一遍，记得更牢。" : `还有 ${steps.length - st.mastered.length} 个步骤未标记为已掌握，可以点上方进度条回去看看。`)]),
        ]),
        goal ? el("p", { class: "prose", style: "margin:0 0 14px", html: "<b>本节目标：</b>" + marked.parseInline(goal) }) : null,
        el("ul", { class: "recap" }, steps.map((s, k) => el("li", { style: `animation-delay:${k * 50}ms` }, [
          el("span", { class: "chk", html: ICON.check, style: st.mastered.includes(k) ? null : "background:var(--line-strong)" }),
          el("div", {}, [el("div", { html: inlineCode(s.title) }), s.kind !== s.title ? el("small", {}, s.kind) : null]),
        ])))
      );
    }

    // 笔记
    const ta = el("textarea", { placeholder: "用自己的话写 3 句：这节解决什么问题？关键代码是哪几行？面试官问起来我怎么讲？" });
    ta.value = Store.getNote(lesson.id);
    ta.oninput = () => Store.setNote(lesson.id, ta.value);
    box.append(el("div", { class: "notes", style: "margin-bottom:22px" }, [el("b", {}, "我的笔记 / 面试复述稿"), ta]));

    const actions = el("div", { class: "done-actions" }, [
      el("button", { class: "btn ghost", onclick: () => goStep(0, "prev") }, [svg("left"), "从第一步复习"]),
    ]);
    if (unitComplete && nextUnitFirst) actions.append(el("a", { class: "btn primary lg", href: "#/lesson/" + nextUnitFirst.lesson.id }, [`进入下一章：${nextUnitFirst.unit.title}`, svg("right")]));
    else if (next) actions.append(el("a", { class: "btn primary lg", href: "#/lesson/" + next.lesson.id }, [`下一节：${next.lesson.title}`, svg("right")]));
    else actions.append(el("a", { class: "btn primary lg", href: "#/" }, ["回到学习总览", svg("right")]));
    box.append(actions);
  }

  // ---------------------------------------------------------------- 代码卡片
  function gutterText(code) { return Array.from({ length: Math.max(1, code.split("\n").length) }, (_, i) => i + 1).join("\n"); }
  function highlight(code) { try { return window.hljs.highlight(code, { language: "python" }).value; } catch (e) { return esc(code); } }
  function cbtn(cls, iconName, label, onclick, title) {
    return el("button", { class: "cbtn " + cls, onclick, title: title || null }, [iconName ? svg(iconName) : null, label != null ? el("span", { class: "lbl" }, label) : null]);
  }
  function copyBtn(getText) { const b = cbtn("", "copy", "复制", () => copyText(getText(), b), "复制代码"); return b; }

  function cardFrame(kind, file, badge, buttons, body, foot) {
    return el("div", { class: "code-card " + kind }, [
      el("div", { class: "code-head" }, [
        el("div", { class: "dots" }, [el("i"), el("i"), el("i")]),
        el("div", { class: "code-title" }, [el("span", { class: "file" }, file), badge ? el("span", { class: "badge" }, badge) : null]),
        el("div", { class: "btn-row", style: "gap:6px" }, buttons),
      ]),
      body, foot,
    ]);
  }

  function readOnlyBody(code) {
    return el("div", { class: "code-body" }, [
      el("div", { class: "gutter" }, gutterText(code)),
      el("div", { class: "code-scroll" }, el("pre", {}, el("code", { class: "hljs language-python", html: highlight(code) }))),
    ]);
  }

  function outputArea() { return el("div", { class: "output", hidden: true }); }

  function showResult(out, res) {
    out.hidden = false;
    out.innerHTML = "";
    out.append(el("div", { class: "out-label" }, "OUTPUT"));
    if (res.stdout) out.append(el("pre", {}, res.stdout));
    (res.html || []).forEach((h) => out.append(el("div", { class: "table-wrap", html: h })));
    (res.images || []).forEach((b64) => out.append(el("img", { class: "plot", src: "data:image/png;base64," + b64, alt: "图表输出" })));
    if (res.error) {
      out.append(el("pre", { class: "stderr" }, res.error));
      if (window.AIAssistant) {
        const tail = res.error.trim().split("\n").slice(-12).join("\n");
        out.append(el("button", { class: "cbtn ask-ai", onclick: () => window.AIAssistant.ask(`我运行代码时报错了，请解释报错原因，并告诉我该怎么改（如果是手写挑战，先给提示，不要直接给完整答案）：\n\n${tail}`) },
          [el("span", { class: "lbl" }, "✦ 让 AI 解释这个报错")]));
      }
    }
    if (!res.stdout && !res.error && !(res.html || []).length && !(res.images || []).length)
      out.append(el("div", { class: "muted" }, "运行完成，没有输出。可以用 print() 或 show(df) 查看结果。"));
  }

  async function runInto(code, out, btn) {
    const label = btn.querySelector(".lbl");
    const old = label.textContent;
    btn.disabled = true; label.textContent = "运行中…";
    out.hidden = false;
    out.innerHTML = `<div class="out-label">OUTPUT</div><div class="muted">首次运行需要下载 Python 环境（约 10～30 秒），之后会快很多…</div>`;
    try { const res = await PyRunner.run(code); showResult(out, res); return res; }
    catch (e) { showResult(out, { error: String(e) }); return { error: String(e) }; }
    finally { btn.disabled = false; label.textContent = old; }
  }

  function demoBlock(t) {
    const code = t.text.replace(/\s+$/, "");
    const out = outputArea();
    const runBtn = cbtn("run", "play", "运行", () => runInto(code, out, runBtn));
    return cardFrame("demo", "example.py", "示例 · 只读", [copyBtn(() => code), runBtn], readOnlyBody(code), out);
  }

  function editorBlock(t, ctx) {
    const isCh = t._kind === "challenge";
    const key = `${ctx.lessonId}#${t._kind}-${t._n}`;
    const initial = t.text.replace(/\s+$/, "");
    const ta = el("textarea", { class: "editor", spellcheck: "false", autocapitalize: "off", autocomplete: "off", "aria-label": isCh ? "手写挑战代码编辑区" : "仿写练习代码编辑区" });
    ta.value = Store.getDraft(key) ?? initial;
    const gutter = el("div", { class: "gutter" });
    const fit = () => { gutter.textContent = gutterText(ta.value); ta.style.height = "auto"; ta.style.height = Math.max(126, ta.scrollHeight) + "px"; };
    ta.addEventListener("input", () => { Store.setDraft(key, ta.value); fit(); });
    ta.addEventListener("keydown", (e) => {
      if (e.key === "Tab") {
        e.preventDefault();
        const s = ta.selectionStart, en = ta.selectionEnd;
        ta.value = ta.value.slice(0, s) + "    " + ta.value.slice(en);
        ta.selectionStart = ta.selectionEnd = s + 4;
        ta.dispatchEvent(new Event("input"));
      }
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); (checkBtn || runBtn).click(); }
    });
    requestAnimationFrame(fit);
    // 在隐藏的步骤里 scrollHeight 为 0，切换显示时再计算一次
    new IntersectionObserver((ents) => ents.forEach((en) => en.isIntersecting && fit())).observe(ta);

    const out = outputArea();
    const runBtn = cbtn("", "play", "运行", () => runInto(ta.value, out, runBtn));
    let checkBtn = null;
    let card;
    if (isCh && t._check) {
      checkBtn = cbtn("check", "flask", "提交检查", async () => {
        const res = await runInto(ta.value + "\n\n# ===== 自动检查 =====\n" + t._check, out, checkBtn);
        if (!res.error) {
          setPractice("challenge");
          card.classList.add("solved");
          out.prepend(el("div", { class: "banner ok" }, "全部检查通过。试着隔天关掉参考答案，再从空白写一遍。"));
        } else {
          card.classList.remove("solved");
          out.prepend(el("div", { class: "banner err" }, "还没通过：看下面 AssertionError 后面的提示，改完再提交。"));
        }
      });
    }
    const resetBtn = cbtn("", "reset", null, () => {
      if (confirm("恢复成初始代码？你的修改会丢失。")) { ta.value = initial; Store.clearDraft(key); fit(); }
    }, "恢复初始代码");
    const foot = el("div", { class: "code-foot" }, [
      el("span", {}, "Tab 缩进 · ⌘/Ctrl + Enter " + (checkBtn ? "提交检查" : "运行") + " · 自动保存草稿"),
      !isCh ? el("button", { class: "cbtn", onclick: (e) => { setPractice("mimic"); e.currentTarget.classList.add("copied"); e.currentTarget.querySelector(".lbl").textContent = "已标记仿写完成 ✓"; } },
        el("span", { class: "lbl" }, Store.getLesson(ctx.lessonId).mimic ? "已标记仿写完成 ✓" : "标记仿写完成")) : null,
    ]);
    const body = el("div", { class: "code-body" }, [gutter, el("div", { class: "code-scroll" }, ta)]);
    card = cardFrame(isCh ? "challenge" : "mimic", isCh ? "challenge.py" : "practice.py", isCh ? "手写挑战" : "仿写练习",
      [copyBtn(() => ta.value), resetBtn, runBtn, checkBtn], body, el("div", {}, [foot, out]));
    if (isCh && Store.getLesson(ctx.lessonId).challenge) card.classList.add("solved");
    return card;
  }

  function solutionBlock(t) {
    const code = t.text.replace(/\s+$/, "");
    return el("details", { class: "solution" }, [
      el("summary", {}, [el("span", { class: "chev", html: ICON.chev }), "查看参考答案 · 建议先独立尝试 15 分钟"]),
      cardFrame("demo", "solution.py", "参考答案", [copyBtn(() => code)], readOnlyBody(code), null),
    ]);
  }

  function quizBlock(t, ctx) {
    let q;
    try { q = JSON.parse(t.text); } catch (e) { return el("div", { class: "banner err" }, "quiz 块 JSON 格式错误：" + e.message); }
    const key = `quiz-${t._n}`;
    const fbInner = el("div", { class: "inner" });
    const fb = el("div", { class: "quiz-fb" }, el("div", {}, fbInner));
    const box = el("div", { class: "quiz" });
    const opts = el("div", { class: "quiz-opts", role: "group" });
    q.options.forEach((text, i) => {
      const b = el("button", { class: "quiz-opt" }, [el("span", { class: "key" }, String.fromCharCode(65 + i)), el("span", { html: inlineCode(text) })]);
      b.onclick = () => {
        const right = i === q.answer;
        opts.querySelectorAll(".quiz-opt").forEach((x) => x.classList.remove("wrong"));
        if (right) {
          opts.querySelectorAll(".quiz-opt").forEach((x, k) => { x.classList.toggle("right", k === i); x.classList.toggle("dim", k !== i); });
          box.classList.add("correct");
          fb.className = "quiz-fb ok";
          fbInner.innerHTML = "<b>答对了。</b>" + (q.explain ? " " + marked.parseInline(q.explain) : "");
          ctx.quizState.correct.add(key);
          if (ctx.quizState.correct.size >= ctx.quizState.total) setPractice("understand");
        } else {
          if (box.classList.contains("correct")) return;
          b.classList.add("wrong");
          box.classList.remove("shake"); void box.offsetWidth; box.classList.add("shake");
          fb.className = "quiz-fb err";
          fbInner.innerHTML = "<b>再想想。</b> " + (q.hint ? marked.parseInline(q.hint) : "不着急，回到前面的讲解或代码里找找线索，再选一次。");
        }
        requestAnimationFrame(() => fb.classList.add("show"));
      };
      opts.append(b);
    });
    box.append(
      el("div", { class: "quiz-kicker" }, q.code ? "预测输出" : "随堂小测"),
      el("div", { class: "quiz-q", html: marked.parseInline(q.q) }),
      q.code ? cardFrame("demo", "predict.py", "先想，再选", [], readOnlyBody(q.code), null) : null,
      opts, fb
    );
    return box;
  }

  // ---------------------------------------------------------------- 路由 & 键盘
  async function route() {
    closeNav();
    const h = location.hash || "#/";
    const m = h.match(/^#\/lesson\/([^/]+)(?:\/([^/]+))?$/);
    if (m) await renderLesson(decodeURIComponent(m[1]), m[2]);
    else {
      if (h === "#/method") await renderMethod(); else renderHome();
      renderTOC();
      window.scrollTo(0, 0);
    }
  }

  document.addEventListener("keydown", (e) => {
    if (!view || e.altKey || e.ctrlKey || e.metaKey) return;
    const tag = (e.target.tagName || "").toLowerCase();
    if (tag === "textarea" || tag === "input" || e.target.isContentEditable) return;
    if (e.key === "ArrowRight") { e.preventDefault(); goStep(view.cur + 1, "next"); }
    if (e.key === "ArrowLeft") { e.preventDefault(); goStep(view.cur - 1, "prev"); }
  });

  async function init() {
    $("#menuBtn").onclick = () => document.body.classList.toggle("nav-open");
    $("#scrim").onclick = closeNav;
    $("#toc").addEventListener("click", (e) => { if (e.target.closest("a")) closeNav(); });
    try {
      catalog = await fetch(cfg.catalogUrl).then((r) => r.json());
    } catch (e) {
      app.innerHTML = `<div class="lesson card"><h2>无法加载课程目录</h2><p>请通过 GitHub Pages 网址访问，或在项目目录运行本地服务器（不要直接双击 index.html）：</p><pre>python -m http.server 8000</pre><p>然后访问 <code>http://localhost:8000</code></p></div>`;
      $("#toc").textContent = "";
      return;
    }
    lessonIndex = catalog.units.filter((u) => u.status === "ready").flatMap((u) => u.lessons.map((l) => ({ unit: u, lesson: l })));
    const firstOpen = lessonIndex.find((x) => !lessonState(x.lesson.id).done);
    if (firstOpen) openUnits.add(firstOpen.unit.id);
    window.addEventListener("hashchange", route);
    route();
  }

  init();
})();
