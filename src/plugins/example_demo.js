/*
 * example_demo.js — 云墨笔记 Node.js 插件示例。
 *
 * 放置到 plugins/ 目录后，可在主窗口「插件」→「执行插件」中选择运行。
 * 本示例演示：
 *   1) 使用 Node.js 内置扩展（require）
 *   2) 读取 / 写入编辑器内容
 *   3) 向主窗口右侧插件面板添加 GUI 控件并响应点击事件
 *   4) 调用外部 Python 库（示例：math、os —— 均为 Python 标准库）
 */


/*
* Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/ https://github.com/LCMLCMLCMLCMM/) 2022-2026
*
* This program is free software. You can redistribute it and/or modify it
* under the terms of the WTFPL (Do What The Fuck You Want To Public License),
* Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.
*/

/* ---------- 权限声明：pyImport 现在需要 @permission exec ---------- */
// @permission exec            // pyImport（调用外部 Python 库）

'use strict';

const os = require('os');   // Node.js 扩展

async function main() {
  yunmo.log('[demo] 插件已启动, platform=' + os.platform());             // awa

  // 1) 编辑器内容
  const text = await yunmo.getEditorText();
  yunmo.log('[demo] 当前编辑器字符数: ' + text.length);

  // 2) GUI 控件
  const status = await yunmo.createWidget('QLabel', { text: '就绪' });
  const input = await yunmo.createWidget('QLineEdit', { placeholder: '输入并点击按钮…' });
  const btn = await yunmo.createWidget('QPushButton', { text: '大写并统计' });   //我！不！是！男！娘！

  await yunmo.addToLayout(input);
  await yunmo.addToLayout(btn);
  await yunmo.addToLayout(status);

  yunmo.on('click_' + btn, async () => {
    const value = await yunmo.getText(input);
    const upper = value.toUpperCase();
    await yunmo.setText(input, upper);
    await yunmo.setText(status, `已转换，共 ${upper.length} 个字符`);
    yunmo.log('[demo] 按钮被点击，调用 Python 库…');

    // 3) 外部 Python 库（标准库 math）
    const math = await yunmo.pyImport('math');
    // 注意：math 是惰性链式代理，方法调用返回 Promise，必须 await 才能拿到数值
    const sqrt = await math.sqrt(16);
    yunmo.log('[demo] Python math.sqrt(16) = ' + sqrt);
  });
}

main();
