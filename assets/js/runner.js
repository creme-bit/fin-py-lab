/**
 * 浏览器内 Python 运行器（基于 Pyodide，WebAssembly 版 CPython）
 * ------------------------------------------------------------
 * - 懒加载：第一次点击“运行”时才下载（约 10~20MB，之后浏览器会缓存）
 * - 自动按 import 语句加载 numpy / pandas / sklearn / matplotlib / lightgbm
 * - 每次运行使用全新命名空间，保证每段代码“自包含”，和本地 python 运行结果一致
 * - 支持：print 输出、show(df) 表格展示、matplotlib 图片展示、报错回溯
 */
(function () {
  const cfg = window.APP_CONFIG;
  let pyodidePromise = null;

  const PRELUDE = `
import sys, io, base64, os, traceback
os.environ["MPLBACKEND"] = "AGG"
_HTML_OUT = []

def show(obj, max_rows=20):
    """在网页上以表格展示 DataFrame / Series；其他对象直接 print。"""
    try:
        import pandas as pd
        if isinstance(obj, pd.Series):
            obj = obj.to_frame()
        if isinstance(obj, pd.DataFrame):
            _HTML_OUT.append(obj.to_html(max_rows=max_rows, float_format=lambda x: f"{x:.4f}", border=0))
            return
    except ImportError:
        pass
    print(obj)

def _collect_figs():
    if "matplotlib" not in sys.modules:
        return []
    import matplotlib.pyplot as plt
    out = []
    for n in plt.get_fignums():
        buf = io.BytesIO()
        plt.figure(n).savefig(buf, format="png", dpi=90, bbox_inches="tight")
        out.append(base64.b64encode(buf.getvalue()).decode())
    plt.close("all")
    return out

def _run_user(code):
    _HTML_OUT.clear()
    ns = {"__name__": "__main__", "show": show}
    err = None
    try:
        exec(compile(code, "<你的代码>", "exec"), ns)
    except BaseException:
        et, ev, tb = sys.exc_info()
        err = "".join(traceback.format_exception(et, ev, tb.tb_next))
    return [err, list(_HTML_OUT), _collect_figs()]
`;

  function setStatus(text, cls) {
    const el = document.getElementById("pyStatus");
    if (!el) return;
    const label = el.querySelector("span");
    if (label) label.textContent = "Python " + text;   // 保留状态圆点
    else el.textContent = "Python：" + text;
    el.className = "py-status " + (cls || "");
  }

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = src;
      s.onload = resolve;
      s.onerror = () => reject(new Error("无法加载 " + src + "（检查网络 / 是否被墙）"));
      document.head.appendChild(s);
    });
  }

  async function getPyodide() {
    if (!pyodidePromise) {
      pyodidePromise = (async () => {
        setStatus("加载中（首次约 10~30 秒）…", "busy");
        await loadScript(cfg.pyodideBase + "pyodide.js");
        const py = await window.loadPyodide({ indexURL: cfg.pyodideBase });
        await py.runPythonAsync(PRELUDE);
        setStatus("就绪", "ok");
        return py;
      })().catch((e) => {
        pyodidePromise = null;
        setStatus("加载失败", "err");
        throw e;
      });
    }
    return pyodidePromise;
  }

  let queue = Promise.resolve(); // 串行执行，避免输出互相串台

  /** @returns {Promise<{stdout:string, error:string|null, html:string[], images:string[]}>} */
  function run(code) {
    const job = queue.then(async () => {
      const py = await getPyodide();
      setStatus("安装依赖包…", "busy");
      await py.loadPackagesFromImports(code);
      setStatus("运行中…", "busy");
      const chunks = [];
      py.setStdout({ batched: (s) => chunks.push(s) });
      py.setStderr({ batched: (s) => chunks.push(s) });
      const fn = py.globals.get("_run_user");
      const res = fn(code);
      const [error, html, images] = res.toJs();
      res.destroy();
      fn.destroy();
      setStatus("就绪", "ok");
      const stdout = chunks.filter((c) => !/^Matplotlib is building the font cache/.test(c)).join("\n");
      return { stdout, error, html, images };
    });
    queue = job.catch(() => {});
    return job;
  }

  window.PyRunner = { run, preload: getPyodide };
})();
