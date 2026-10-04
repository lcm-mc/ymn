/*
 * example_advanced.js — 云墨笔记 Node.js 插件「新 API 与权限」示例。
 *
 * 放置在 plugins/ 目录后，可在主窗口「插件」→「执行插件」中选择运行。
 *
 * 本示例演示：
 *   1) 声明式权限（Declaration）——在文件头用 @permission 声明所需权限。
 *      主进程只有在插件声明了对应权限后才会放开该能力，
 *      未声明的受保护方法会被拒绝。
 *   2) 编辑器增强 API（getCharacterCount / getSelection / setSelection …）
 *   3) 会话 / 配置 API（getConfig / setConfig / getRecentFiles）
 *   4) 系统能力 API（剪贴板 / 环境变量 / 执行命令 / 打开文件与 URL）
 *   5) 文件系统增强 API（listDir / readFileBinary / appendFile …）
 *   6) UI 增强 API（文件对话框 / 输入框 / 状态栏消息）
 *
 * 注意：控制台 / 编辑器里的中文输出用 yunmo.log 查看，控件上的文本会直接显示。
 */

/*
* Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/ https://github.com/LCMLCMLCMLCMM/) 2022-2026
*
* This program is free software. You can redistribute it and/or modify it
* under the terms of the WTFPL (Do What The Fuck You Want To Public License),
* Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.
*/


/* ---------- 权限声明区：把你要用的权限逐个列出 ----------
   编辑器基础 API 默认开放；pyImport/pyCall/pyExecute 等 Python 库桥现在需要 @permission exec。
   以下权限按需声明（不声明则对应 API 会被主进程拒绝）：
 */
// @permission config        // getConfig / setConfig / getRecentFiles
// @permission clipboard     // clipboardRead / clipboardWrite
// @permission env           // getEnv
// @permission exec          // execCommand / pyImport / pyCall / pyExecute（高权限）
// @permission filesystem    // listDir / readFileBinary / writeFileBinary / appendFile / …
// @permission open          // openUrl / openFile
// @permission ui            // openFileDialog / saveFileDialog / inputDialog / showStatusMessage / showAlert
// --------------------------------------------------------

'use strict';

const os = require('os');       // Node.js 内置扩展
const fs = require('fs');       // Node.js 内置扩展
const path = require('path');   // Node.js 内置扩展

async function main() {
  yunmo.log('[adv] 插件已启动, platform=' + os.platform());

  // ---- 1) 编辑器增强 -------------------------------------------------
  // 统计当前文档字符数（无需权限）
  const chars = await yunmo.getCharacterCount();
  yunmo.log('[adv] 当前文档字符数: ' + chars);

  // 全选并替换为一段演示文本（编辑器 API 默认开放）
  const editorText = await yunmo.getEditorText();
  await yunmo.setSelection(0, editorText.length);
  await yunmo.replaceSelectedText(
    '这是插件写入的示例文本\n' +
    '一共有两行，用来演示 getSelection 与选区操作。');

  // 读取当前选区信息（{start, end, text}）
  const sel = await yunmo.getSelection();
  yunmo.log('[adv] 当前选区: start=' + sel.start + ', end=' + sel.end + ', len=' + sel.text.length);

  // 在文档末尾插入一行（insertTextAt）
  const pos = (await yunmo.getEditorText()).length;
  await yunmo.insertTextAt(pos, '\n(由 insertTextAt 追加)');
  await yunmo.setDocumentModified(false);      // 标记为「已保存」，避免退出时提示
  yunmo.log('[adv] 文档未保存标记已清除: ' + (await yunmo.getDocumentModified()));

  // ---- 2) 会话 / 配置（@permission config）--------------------------
  try {
    await yunmo.setConfig('last_plugin_note', 'advanced-example');
    const note = await yunmo.getConfig('last_plugin_note');
    yunmo.log('[adv] 写入配置 key=last_plugin_note, value=' + note);

    const recent = await yunmo.getRecentFiles();
    yunmo.log('[adv] 最近打开文件数: ' + recent.length);

    const fmt = await yunmo.getCurrentFileFormat();
    yunmo.log('[adv] 当前文件格式: ' + fmt);
  } catch (e) {
    yunmo.log('[adv] config API 不可用: ' + e.message + ' （需声明 @permission config）');
  }

  // ---- 3) 系统能力 ------------------------------------------------
  // 剪贴板（@permission clipboard）
  try {
    await yunmo.clipboardWrite('[adv] 来自插件的剪贴板内容');
    const cb = await yunmo.clipboardRead();
    yunmo.log('[adv] 剪贴板往返: ' + cb);
  } catch (e) {
    yunmo.log('[adv] clipboard 不可用: ' + e.message);
  }

  // 环境变量（@permission env）
  try {
    const home = await yunmo.getEnv('USERPROFILE') || await yunmo.getEnv('HOME');
    yunmo.log('[adv] 用户主目录(env): ' + home);
  } catch (e) {
    yunmo.log('[adv] env 不可用: ' + e.message);
  }

  // 执行外部命令（@permission exec）
  try {
    // 用当前进程宿主 Python 打印一行，展示「插件 - 主进程 - 外部命令」链路
    const sysInfo = await yunmo.getSystemInfo();
    const r = await yunmo.execCommand({
      args: [sysInfo.python_exe || 'python', '-c', 'print(6*7)'],
      timeout: 10
    });
    yunmo.log('[adv] execCommand -> code=' + r.code + ', stdout=' + (r.stdout || '').trim());
  } catch (e) {
    yunmo.log('[adv] exec 不可用: ' + e.message + ' （需声明 @permission exec）');
  }

  // 打开文件 / URL（@permission open）
  try {
    const info = await yunmo.getPluginInfo();
    await yunmo.openFile({ path: info.plugin_path });   // 用系统默认程序打开本插件文件
    yunmo.log('[adv] 已调用系统默认程序打开插件文件');
  } catch (e) {
    yunmo.log('[adv] open 不可用: ' + e.message);
  }

  // ---- 4) 文件系统增强（@permission filesystem）-------------------
  try {
    const info = await yunmo.getPluginInfo();
    const dirPath = info.plugin_dir;

    const entries = await yunmo.listDir(dirPath);
    yunmo.log('[adv] 插件目录共 ' + entries.length + ' 个条目');

    // 二进制读取 / 写入（base64）
    const src = path.join(dirPath, 'example_advanced.js');
    const b64 = await yunmo.readFileBinary(src);
    const tmpPath = path.join(os.tmpdir(), 'yunmo_demo_copy.js');
    await yunmo.writeFileBinary({ path: tmpPath, base64: b64.base64 });
    yunmo.log('[adv] 复制自身到临时目录: ' + tmpPath + ' exists=' + (await yunmo.pathExists(tmpPath)));

    // 追加写
    const logPath = path.join(os.tmpdir(), 'yunmo_demo_append.txt');
    await yunmo.appendFile(logPath, 'line1\n');
    await yunmo.appendFile(logPath, 'line2\n');
    yunmo.log('[adv] 追加写完成: ' + logPath);
  } catch (e) {
    yunmo.log('[adv] filesystem 不可用: ' + e.message);
  }

  // ---- 5) UI 增强（@permission ui）-------------------------------
  try {
    await yunmo.showStatusMessage('[adv] 高级示例插件运行中…', 5000);
    const savedPath = await yunmo.saveFileDialog({
      title: '用插件保存一份示例文件',
      filter: '文本文件 (*.txt);;所有文件 (*.*)'
    });
    if (savedPath) {
      const fsr = require('fs');
      fsr.writeFileSync(savedPath, '由云墨笔记插件保存的内容', 'utf-8');
      yunmo.log('[adv] 已保存到: ' + savedPath);
    }

    const inp = await yunmo.inputDialog({
      title: '插件输入',
      label: '请输入一句话:',
      default: '你好，云墨笔记'
    });
    if (inp.ok) await yunmo.showAlert({ level: 'info', title: '插件提示', text: '你输入了: ' + inp.text });
  } catch (e) {
    yunmo.log('[adv] ui 不可用: ' + e.message);
  }

  // 结束插件的可选提示
  yunmo.log('[adv] 示例完成。若部分 API 提示「missing permission」，请在文件头补上对应 @permission 声明。');
}

main();
