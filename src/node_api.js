/*
 * node_api.js —  Node.js 插件桥接运行时（Node preload）。
 *
 *
 * 该文件通过 `node -r node_api.js <插件.js>` 预加载到每个插件进程中。
 * 预加载后，插件可访问全局对象 `globalThis.yunmo`，通过它与 Python 主进程
 * 以「JSON 行协议」通信（stdout 发请求 / stdin 收响应），从而：
 *   - 创建并操控 PySide6 控件（往主窗口添加 GUI 控件）
 *   - 调用外部 Python 库（pyImport / pyCall）
 *   - 读取 / 写入当前编辑器内容（getEditorText / setEditorText / setCursorText…）
 *   - 使用 Node.js 扩展（原生 require：fs、path、http、npm 模块等）
 *
 * 协议：每条消息为一行 JSON。
 *   插件 -> 主进程 : {"type":"request","id":<n>,"method":"...","params":{...}}
 *   主进程 -> 插件 : {"type":"response","id":<n>,"ok":true,"result":...}
 *                     {"type":"response","id":<n>,"ok":false,"error":"..."}
 *   主进程 -> 插件 : {"type":"event","name":"...","data":...}  （主动推送事件）
 *   Python 库桥特殊约定：
 *     - pyImport / pyGetAttr / pyCall 的“结果”可能是：
 *         { "__py_handle__": <int>, "__py_name__": "..." }   （对象/可调用 -> 代理）
 *         <裸值>                                             （标量/字符串 -> 直接返回）
 */

//Copyright (C) LCM_MC 2026
'use strict';

const readline = require('readline');

// ---------------------------------------------------------------------------
// 底层 RPC：发出请求、等待响应
// ---------------------------------------------------------------------------
const pending = new Map();
let nextId = 1;

const RPC_TIMEOUT_MS = 30000;  // 主进程 30s 不响应即拒绝
const MAX_PENDING = 1000;      // pending 上限，超出即拒绝（防内存泄漏/DoS）

function sendRaw(msg) {
  process.stdout.write(JSON.stringify(msg) + '\n');
}

function rpc(method, params) {
  return new Promise((resolve, reject) => {
    if (pending.size >= MAX_PENDING) {
      reject(new Error('yunmo bridge: too many pending requests'));
      return;
    }
    const id = nextId++;
    const timer = setTimeout(() => {
      if (pending.delete(id)) {
        reject(new Error('yunmo bridge: rpc timeout for ' + method));
      }
    }, RPC_TIMEOUT_MS);
    pending.set(id, { resolve, reject, timer });
    sendRaw({ type: 'request', id, method, params: params || {} });
  });
}

const rl = readline.createInterface({ input: process.stdin });
rl.on('line', (line) => {
  if (!line) return;
  let msg;
  try {
    msg = JSON.parse(line);
  } catch (e) {
    return; // 忽略非 JSON 输出
  }
  if (msg && msg.type === 'response') {
    const rec = pending.get(msg.id);
    if (!rec) return;
    pending.delete(msg.id);
    if (rec.timer) clearTimeout(rec.timer);
    if (msg.ok) rec.resolve(msg.result);
    else rec.reject(new Error(String(msg.error || 'yunmo bridge error')));
  } else if (msg && msg.type === 'event') {
    if (bridge._events && Array.isArray(bridge._events[msg.name])) {
      for (const h of bridge._events[msg.name]) {
        try {
          h(msg.data);      //为啥他们要我穿女装女装：(
        } catch (e) {
          bridge.log('event handler error: ' + e.message);
        }
      }
    }
  } else if (msg && msg.type === 'shutdown') {
    // 主进程要求优雅关闭：排空 stdout 后正常退出，避免被 TerminateProcess
    // 强杀而触发 ProcessError.Crashed / 残留子进程。
    try {
      process.stdout.write(JSON.stringify({
        type: 'response', id: (msg && msg.id) || (nextId++), ok: true, result: 'bye'
      }) + '\n', () => process.exit(0));
      // 若写入回调不被触发，兜底强制退出
      setTimeout(() => process.exit(0), 200);
    } catch (_) {
      process.exit(0);
    }
  }
});

// 校验事件名：仅接受安全字符串，避免 __proto__/constructor 等原型链键
function isValidEventName(name) {
  return typeof name === 'string' &&
         name.length > 0 &&
         name.length <= 128 &&
         name !== '__proto__' &&
         name !== 'constructor' &&
         name !== 'prototype';
}

// ---------------------------------------------------------------------------
// 面向插件的公开 API
// ---------------------------------------------------------------------------
const bridge = (globalThis.yunmo = {
  // 事件分发表：event name -> [回调]
  _events: {},

  // ---- 通用 ----
  log: (...args) => { rpc('log', { text: args.join(' ') }).catch(() => {}); },
  ready: () => rpc('pluginReady', {}).then(() => undefined),
  sleep: (ms) => new Promise((r) => setTimeout(r, Math.max(0, ms))),

  // ---- 编辑器内容 ----
  getEditorText: () => rpc('getEditorText', {}),
  setEditorText: (text) => rpc('setEditorText', { text: String(text) }),
  getSelectedText: () => rpc('getSelectedText', {}),
  replaceSelectedText: (text) => rpc('replaceSelectedText', { text: String(text) }),
  insertText: (text) => rpc('insertText', { text: String(text) }),
  getEditorPath: () => rpc('getEditorPath', {}),
  // 光标位置 {block, column}
  getCursorPosition: () => rpc('getCursorPosition', {}),
  setCursorPosition: (block, column) => rpc('setCursorPosition', { block, column }),
  // 文档总块（行）数
  getBlockCount: () => rpc('getBlockCount', {}),
  // 读取指定行内容（行号从 0 开始）
  getLineText: (line) => rpc('getLineText', { line }),

  // ---- 编辑器增强 ----
  // 设置选区 [start, end)；获取选区的 {start, end, text}
  setSelection: (start, end) => rpc('setSelection', { start, end }),
  getSelection: () => rpc('getSelection', {}),
  // 在指定文档位置插入文本
  insertTextAt: (position, text) => rpc('insertTextAt', { position, text }),
  // 文档总字符数
  getCharacterCount: () => rpc('getCharacterCount', {}),
  // 文档是否有未保存修改（读取 / 设置）
  getDocumentModified: () => rpc('getDocumentModified', {}),
  setDocumentModified: (modified) => rpc('setDocumentModified', { modified: !!modified }),

  // ---- 会话 / 配置（需 @permission config） ----
  getConfig: (key) => rpc('getConfig', { key: key == null ? null : String(key) }),
  setConfig: (key, value) => rpc('setConfig', { key: String(key), value }),
  getRecentFiles: () => rpc('getRecentFiles', {}),
  getCurrentFileFormat: () => rpc('getCurrentFileFormat', {}),
  getAppTitle: () => rpc('getAppTitle', {}),

  // ---- 事件监听（主进程主动推送，例如控件点击） ----
  on: (name, handler) => {
    if (!isValidEventName(name)) {
      return Promise.reject(new Error('yunmo bridge: invalid event name'));
    }
    if (!Object.prototype.hasOwnProperty.call(bridge._events, name)) {
      bridge._events[name] = [];
    }
    bridge._events[name].push(handler);
    return rpc('subscribeEvent', { name }).then(() => undefined);
  },
  // 移除某个事件监听（可选：注册时的 handler 引用）
  off: (name, handler) => {
    if (!isValidEventName(name)) return;
    const arr = bridge._events[name];
    if (!arr) return;
    if (typeof handler === 'function') {
      const i = arr.indexOf(handler);
      if (i >= 0) arr.splice(i, 1);
    } else {
      delete bridge._events[name];
    }
  },

  // ---- 控件（widget）管理 ----
  // 创建控件，返回控件句柄（数字 id）。type 为 PySide6 控件类名（如 QLabel、QPushButton、QLineEdit）。
  createWidget: (type, props) => rpc('createWidget', { type: String(type), props: props || {} }),
  setText: (handle, text) => rpc('setWidgetText', { handle, text: String(text) }),
  getText: (handle) => rpc('getWidgetText', { handle }),
  setWidgetProperty: (handle, prop, value) => rpc('setWidgetProperty', { handle, prop: String(prop), value }),
  // 读取控件属性（enabled / visible / tooltip 等）
  getWidgetProperty: (handle, prop) => rpc('getWidgetProperty', { handle, prop: String(prop) }),
  // 布局：把控件放入主容器的布局中
  addToLayout: (handle, index) => rpc('addToLayout', { handle, index: index == null ? null : index }),
  // 清空插件面板中的所有控件
  clearPluginPanel: () => rpc('clearPluginPanel', {}),
  // 下拉框 / 列表：设置条目
  setWidgetItems: (handle, items) => rpc('setWidgetItems', { handle, items: items || [] }),
  // 下拉框 / 列表：读取 / 设置当前索引
  getCurrentIndex: (handle) => rpc('getWidgetCurrentIndex', { handle }),
  setCurrentIndex: (handle, index) => rpc('setWidgetCurrentIndex', { handle, index }),
  // 读取当前选中的条目文本
  getCurrentItemText: (handle) => rpc('getWidgetCurrentItemText', { handle }),
  // 复选框：读取 / 设置选中状态
  setWidgetChecked: (handle, checked) => rpc('setWidgetChecked', { handle, checked: !!checked }),
  getWidgetChecked: (handle) => rpc('getWidgetChecked', { handle }),

  // ---- 消息框 ----
  // level: 'info' | 'warning' | 'question' | 'critical'
  showMessage: (level, title, text) => rpc('showMessage', { level: String(level), title, text: String(text) }),

  // ---- 窗口（主窗口标题） ----
  getWindowTitle: () => rpc('getWindowTitle', {}),
  setWindowTitle: (title) => rpc('setWindowTitle', { title: String(title) }),

  // ---- 系统 / 插件环境信息 ----
  getSystemInfo: () => rpc('getSystemInfo', {}),
  getPluginInfo: () => rpc('getPluginInfo', {}),
  getLanguage: () => rpc('getLanguage', {}),

  // ---- 文件读写（经由主进程，跨平台；主进程侧要求 @permission filesystem） ----
  readFile: (path) => rpc('readFile', { path: String(path) }),
  writeFile: (path, content) => rpc('writeFile', { path: String(path), content: String(content) }),

  // ---- 系统能力（需对应 @permission） ----
  // 剪贴板读写（@permission clipboard）
  clipboardRead: () => rpc('clipboardRead', {}),
  clipboardWrite: (text) => rpc('clipboardWrite', { text: String(text) }),
  // 用系统默认程序打开 URL / 文件（@permission open）
  openUrl: (url) => rpc('openUrl', { url: String(url) }),
  openFile: (args) => rpc('openFile', args || {}),   // { path, app? }
  // 读取环境变量（@permission env）；name 省略时返回全部环境变量
  getEnv: (name) => rpc('getEnv', { name: name == null ? null : String(name) }),
  // 执行外部命令（@permission exec）。{ args: [...], timeout? } 或 { cmd: 'shell 命令', timeout? }
  execCommand: (opts) => rpc('execCommand', opts || {}),

  // ---- 文件系统增强（@permission filesystem） ----
  listDir: (path) => rpc('listDir', { path: String(path == null ? '.' : path) }),
  pathExists: (path) => rpc('pathExists', { path: String(path) }),
  appendFile: (path, content) => rpc('appendFile', { path: String(path), content: String(content) }),
  // 二进制读写：readFileBinary 返回 { base64 }；writeFileBinary 接收 base64
  readFileBinary: (path) => rpc('readFileBinary', { path: String(path) }),
  writeFileBinary: (opts) => rpc('writeFileBinary', opts || {}),  // { path, base64 }
  moveFile: (src, dst) => rpc('moveFile', { src: String(src), dst: String(dst) }),
  removeFile: (path) => rpc('removeFile', { path: String(path) }),

  // ---- UI 增强（@permission ui） ----
  openFileDialog: (opts) => rpc('openFileDialog', opts || {}),   // { title?, dir?, filter? } -> path
  saveFileDialog: (opts) => rpc('saveFileDialog', opts || {}),   // { title?, dir?, filter? } -> path
  inputDialog: (opts) => rpc('inputDialog', opts || {}),         // { title?, label?, default? } -> { ok, text }
  showStatusMessage: (text, timeout) => rpc('showStatusMessage', { text: String(text), timeout: Number(timeout) || 0 }),
  showAlert: (opts) => rpc('showAlert', opts || {}),             // { level, title, text } -> 返回按钮枚举

  // ---- 外部 Python 库支持 ----
  // 导入 Python 模块，返回代理对象。可通过 obj.attr 取属性、obj(...) 调用。
  pyImport: (moduleName) => rpc('pyImport', { module: String(moduleName) }).then(unwrapPyResult),
  // 直接在插件中调用一个已导入的 Python 对象（句柄）
  pyCall: (handle, args) => rpc('pyCall', { handle, args: args || [] }).then(unwrapPyResult),
  // 释放之前 pyImport / 取属性得到但不再使用的 Python 对象句柄
  pyRelease: (handle) => rpc('pyRelease', { handle }),
  // 执行任意 Python 代码，返回 repr 字符串
  pyExecute: (code) => rpc('pyExecute', { code: String(code) }),

  // ---- 结束插件 ----
  finish: (result) => rpc('pluginFinish', { result }).then(() => process.exit(0)),
});

// Python 对象代理（惰性链式访问）。
// 一个代理 = 根句柄 handle + 属性路径 path。
//   - 属性访问：proxy.attr -> 返回一个「成员代理」makePyProxy(handle, path+[attr])
//   - 方法调用：await proxy.method(args)  -> 沿 path 解析后调用
//   - 属性取值：await proxy.attr         -> 走 thenable，沿 path 解析取值
//   - 直接调用：proxy(args)（path 为空）   -> 调用对象本身
// 代理 -> {handle, path} 的元数据映射：不再把 _handle/_path 暴露成代理上的属性，
// 避免插件读取句柄并伪造 {__py_handle__:n} 枚举任意已注册对象。
const proxyMeta = new WeakMap();

function makePyProxy(handle, path) {
  path = path || [];
  const target = function pyCallable() {
    const args = sanitizePyArgs(Array.prototype.slice.call(arguments));
    if (path.length === 0) {
      // 调用对象本身
      return bridge.pyCall(handle, args).then(unwrapPyResult);
    }
    return rpc('pyResolvePathCall', { handle, path, args }).then(unwrapPyResult);
  };
  const proxy = new Proxy(target, {
    get(t, name) {
      if (name === 'then') {
        // 根代理（path 为空）不可被当作 thenable，避免 Promise 决议时对它做
        // then 吸收（assimilate）而出错。成员代理（path 非空）作为 thenable，
        // 支持 `await proxy.attr` 解析属性值。
        if (path.length === 0) return undefined;
        return function then(resolve, reject) {
          rpc('pyResolvePath', { handle, path })
            .then((r) => resolve(unwrapPyResult(r)), (e) => reject(e));
        };
      }
      if (name === 'call') {
        // 显式方法调用：proxy.call(name, args) 等价 proxy.name(args)
        return (attrName, args) =>
          makePyProxy(handle, path.concat(String(attrName)))(...(args || []));
      }
      return makePyProxy(handle, path.concat(String(name)));
    },
    apply(target, thisArg, args) {
      return target.apply(this, args);
    },
  });
  proxyMeta.set(proxy, { handle, path });
  return proxy;
}

// 把传给 Python 的参数序列化为可 JSON 直传的形式：
// 直接 python 代理（根句柄 path 为空）-> { '__py_handle__': ... }；其余原样返回。
function sanitizePyArgs(args) {
  return args.map((a) => {
    const meta = (typeof a === 'function') ? proxyMeta.get(a) : undefined;
    if (meta && meta.path.length === 0) {
      return { __py_handle__: meta.handle };
    }
    return a;
  });
}

// 统一解析 Python 桥结果：
//   形如 {"__py_obj__": true, "__py_handle__": n, "__py_name__": "..."}  -> 返回 makePyProxy(n)
//   其它裸值（普通 dict / 标量）-> 原样返回
function unwrapPyResult(res) {
  if (res && typeof res === 'object' && res.__py_obj__ === true &&
      typeof res.__py_handle__ === 'number') {
    return makePyProxy(res.__py_handle__);
  }
  return res;
}

// 把一条日志直接写入协议流（fire-and-forget，不等响应）。
function rawLog(text) {
  try {
    process.stdout.write(JSON.stringify({ type: 'request', id: nextId++, method: 'log', params: { text: String(text) } }) + '\n');
  } catch (_) {/* stdout 关闭时忽略 */}
}

// 同步未捕获异常：进程已进入不可恢复状态，报告给主进程后以退出码 1 结束，
// 让插件开发者看到明确错误而不是“莫名其妙退出”。
process.on('uncaughtException', (err) => {
  const detail = err && err.stack ? err.stack : String(err);
  try { rawLog('[Node插件未捕获异常] ' + detail); } catch (_) {/* noop */}
  process.exit(1);
});

// 未处理的 Promise 拒绝可能是插件内部可恢复的问题（例如某个按钮处理分支出错），
// 仅记录而不退出，避免因单个拒绝杀死整个插件。
process.on('unhandledRejection', (err) => {
  const detail = err && err.stack ? err.stack : (err && err.message ? err.message : String(err));
  rawLog('[Node插件未处理的Promise拒绝] ' + detail);
});
