/*
 * node_api.js — 云墨笔记 Node.js 插件桥接运行时（Node preload）。
 *
 * 该文件通过 `node -r node_api.js <插件.js>` 预加载到每个插件进程中。
 * 预加载后，插件可访问全局对象 `globalThis.yunmo`，通过它与 Python 主进程
 * 以「JSON 行协议」通信（stdout 发请求 / stdin 收响应），从而：
 *   - 创建并操控 PyQt6 控件（往主窗口添加 GUI 控件）
 *   - 调用外部 Python 库（pyImport / pyCall）
 *   - 读取 / 写入当前编辑器内容（getEditorText / setEditorText / setCursorText…）
 *   - 使用 Node.js 扩展（原生 require：fs、path、http、npm 模块等）
 *
 * 协议：每条消息为一行 JSON。
 *   插件 -> 主进程 : {"type":"request","id":<n>,"method":"...","params":{...}}
 *   主进程 -> 插件 : {"type":"response","id":<n>,"ok":true,"result":...}
 *                     {"type":"response","id":<n>,"ok":false,"error":"..."}
 *   主进程 -> 插件 : {"type":"event","name":"...","data":...}  （主动推送事件）
 */

//Copyright (C) LCM_MC 2026
'use strict';

const readline = require('readline');

// ---------------------------------------------------------------------------
// 底层 RPC：发出请求、等待响应
// ---------------------------------------------------------------------------
const pending = new Map();
let nextId = 1;

function sendRaw(msg) {
  process.stdout.write(JSON.stringify(msg) + '\n');
}

function rpc(method, params) {
  return new Promise((resolve, reject) => {
    const id = nextId++;
    pending.set(id, { resolve, reject });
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
  }
});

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

  // ---- 事件监听（主进程主动推送，例如控件点击） ----
  on: (name, handler) => {
    bridge._events[name] = bridge._events[name] || [];
    bridge._events[name].push(handler);
    return rpc('subscribeEvent', { name }).then(() => undefined);
  },

  // ---- 控件（widget）管理 ----
  // 创建控件，返回控件句柄（数字 id）。type 为 PyQt6 控件类名（如 QLabel、QPushButton、QLineEdit）。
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

  // ---- 消息框 ----
  // level: 'info' | 'warning' | 'question' | 'critical'
  showMessage: (level, title, text) => rpc('showMessage', { level: String(level), title, text: String(text) }),

  // ---- 窗口（主窗口标题） ----
  getWindowTitle: () => rpc('getWindowTitle', {}),
  setWindowTitle: (title) => rpc('setWindowTitle', { title: String(title) }),

  // ---- 文件读写（经由主进程，跨平台） ----
  readFile: (path) => rpc('readFile', { path: String(path) }),
  writeFile: (path, content) => rpc('writeFile', { path: String(path), content: String(content) }),
  // ---- 外部 Python 库支持 ----
  // 导入 Python 模块，返回代理对象。可通过 .attr(name) 取属性，.call(...) 调用可调用对象。
  pyImport: (moduleName) => rpc('pyImport', { module: String(moduleName) }).then((handle) =>
      makePyProxy(handle)),
  // 直接在插件中调用一个已导入的 Python 对象（句柄）
  pyCall: (handle, args) => rpc('pyCall', { handle, args: args || [] }),
  // 执行任意 Python 代码，返回 repr 字符串
  pyExecute: (code) => rpc('pyExecute', { code: String(code) }),

  // ---- 结束插件 ----
  finish: (result) => rpc('pluginFinish', { result }).then(() => process.exit(0)),
});

// Python 对象代理：将 .attr / () 调用转成桥接调用
function makePyProxy(handle) {
  const proxy = new Proxy(function pyCallable() {
    const args = Array.prototype.slice.call(arguments);
    return bridge.pyCall(handle, args);
  }, {
    get(t, name) {
      if (name === 'then') return undefined; // 防止被当作 thenable
      if (name === '_handle') return handle;
      if (name === 'call') return (...args) => bridge.pyCall(handle, args);
      return rpc('pyGetAttr', { handle, name: String(name) }).then((h) => makePyProxy(h));
    },
    apply(target, thisArg, args) {
      return bridge.pyCall(handle, Array.prototype.slice.call(args));
    },
  });
  return proxy;
}

// 防止未处理拒绝导致进程无声退出
process.on('unhandledRejection', (err) => {
  bridge.log('unhandledRejection: ' + (err && err.stack ? err.stack : String(err)));
});
