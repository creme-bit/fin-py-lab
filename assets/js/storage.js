/**
 * 进度存储层（扩展点 #1）
 * ------------------------------------------------------------
 * 所有页面只通过 window.Store 读写进度，不直接碰 localStorage。
 * 未来要做多设备同步 / 多用户：实现一个同接口的 RemoteStore
 * （例如调用 Supabase / Firebase / 自建 API），在 config.js 把 storage 改成 "remote" 即可。
 *
 * 数据结构：
 * {
 *   schema: 1,
 *   lessons: { "u0-l1": { understand: true, mimic: false, challenge: false, updatedAt: "..." } },
 *   notes:   { "u0-l1": "我的笔记..." },
 *   drafts:  { "u0-l1#challenge-0": "用户写到一半的代码" }
 * }
 */
(function () {
  const KEY = "finpylab.progress.v1";
  const empty = () => ({ schema: 1, lessons: {}, notes: {}, drafts: {} });

  class LocalStore {
    constructor() {
      try {
        this.data = Object.assign(empty(), JSON.parse(localStorage.getItem(KEY) || "{}"));
      } catch (e) {
        this.data = empty(); // localStorage 不可用（隐私模式等）时退化为内存
      }
    }
    _save() {
      try { localStorage.setItem(KEY, JSON.stringify(this.data)); } catch (e) { /* 忽略 */ }
    }
    getLesson(id) {
      return Object.assign({ understand: false, mimic: false, challenge: false }, this.data.lessons[id] || {});
    }
    setStep(id, step, value) {
      const cur = this.getLesson(id);
      cur[step] = value;
      cur.updatedAt = new Date().toISOString();
      this.data.lessons[id] = cur;
      this._save();
    }
    getNote(id) { return this.data.notes[id] || ""; }
    setNote(id, text) { this.data.notes[id] = text; this._save(); }
    getDraft(key) { return this.data.drafts[key]; }
    setDraft(key, code) { this.data.drafts[key] = code; this._save(); }
    clearDraft(key) { delete this.data.drafts[key]; this._save(); }
    exportJSON() { return JSON.stringify(this.data, null, 2); }
    importJSON(text) {
      const obj = JSON.parse(text);
      if (!obj || obj.schema !== 1) throw new Error("文件格式不对（schema 不匹配）");
      this.data = Object.assign(empty(), obj);
      this._save();
    }
    reset() { this.data = empty(); this._save(); }
  }

  // class RemoteStore { ... 同样的方法签名，内部改为 fetch 调用后端 ... }

  const backends = { local: LocalStore };
  const Impl = backends[(window.APP_CONFIG || {}).storage] || LocalStore;
  window.Store = new Impl();
})();
