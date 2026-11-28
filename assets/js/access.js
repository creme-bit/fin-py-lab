/**
 * 访问策略层（扩展点 #2）
 * ------------------------------------------------------------
 * 首版：所有课程都可访问（个人使用）。
 * courses.json 中每节课都带有 "access" 字段（当前全部为 "free"），
 * 这是给未来留的“标签”，并不在首版里实现任何收费逻辑。
 *
 * 未来如果要开放给他人 / 做会员制，只需要：
 *   1. config.js 打开 features.accounts 与 features.accessControl
 *   2. 在这里实现 currentUser() 与 check()（比如读取登录态里的会员等级）
 *   3. 把部分课程的 access 改成 "member" 之类
 * 课程内容与页面渲染代码都不需要改。
 */
(function () {
  const cfg = window.APP_CONFIG || {};

  window.Access = {
    currentUser() {
      return null; // 首版无登录
    },
    /** @returns {{allowed: boolean, reason?: string}} */
    check(lesson) {
      if (!cfg.features || !cfg.features.accessControl) return { allowed: true };
      // 预留：根据 lesson.access 与 currentUser() 决定
      return { allowed: true };
    },
  };
})();
