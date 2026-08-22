/*
 * example_demo.js — 云墨笔记 Node.js 插件示例。
 *
 * 放置到 plugins/ 目录后，可在主窗口「插件」→「执行插件」中选择运行。
 * 本示例演示：
 *   1) 使用 Node.js 内置扩展（require）
 *   2) 读取 / 写入编辑器内容、光标与行信息
 *   3) 向主窗口右侧插件面板添加 GUI 控件并响应多种事件（点击 / 切换 / 勾选 / 文本变更）
 *   4) 调用外部 Python 库（示例：math、os —— 均为 Python 标准库）
 *   5) 查询系统 / 插件 / 语言环境信息
 */
'use strict';

const os = require('os');   // Node.js 扩展

async function main() {
  yunmo.log('[demo] 插件已启动, platform=' + os.platform());

  // 0) 环境信息
  const sysInfo = await yunmo.getSystemInfo();
  yunmo.log('[demo] Python ' + sysInfo.python_version + ' on ' + sysInfo.platform);

  // 1) 编辑器内容 / 行数 / 光标
  const text = await yunmo.getEditorText();
  const blockCount = await yunmo.getBlockCount();
  yunmo.log('[demo] 当前编辑器字符数: ' + text.length + ', 块数: ' + blockCount);

  // 2) GUI 控件
  const status = await yunmo.createWidget('QLabel', { text: '就绪' });
  const input = await yunmo.createWidget('QLineEdit', { placeholder: '输入并点击按钮…' });
  const btn = await yunmo.createWidget('QPushButton', { text: '大写并统计' });
  const combo = await yunmo.createWidget('QComboBox');
  const chk = await yunmo.createWidget('QCheckBox', { text: '启用统计', checked: true });
  await yunmo.setWidgetItems(combo, ['选项A', '选项B', '选项C']);

  await yunmo.addToLayout(input);
  await yunmo.addToLayout(btn);
  await yunmo.addToLayout(status);
  await yunmo.addToLayout(combo);
  await yunmo.addToLayout(chk);

  // 3) 各控件事件
  yunmo.on('click_' + btn, async () => {
    const value = await yunmo.getText(input);
    const upper = value.toUpperCase();
    await yunmo.setText(input, upper);
    const enabled = await yunmo.getWidgetChecked(chk);
    await yunmo.setText(status, `已转换，共 ${upper.length} 个字符（统计${enabled ? '已' : '未'}启用）`);
    yunmo.log('[demo] 按钮被点击，调用 Python 库…');

    // Python 库（标准库 math）
    if (enabled) {
      const math = await yunmo.pyImport('math');
      // 取属性（await）：math.pi
      const pi = await math.pi;
      // 调用方法（await + 直接调用）：math.sqrt(16)
      const sqrt16 = await math.sqrt(16);
      yunmo.log('[demo] Python math.pi = ' + pi + ', math.sqrt(16) = ' + sqrt16);
      yunmo.pyRelease(math._handle);   // 不再使用则释放句柄
    }
  });

  yunmo.on('switch_' + combo, async () => {
    const idx = await yunmo.getCurrentIndex(combo);
    const item = await yunmo.getCurrentItemText(combo);
    await yunmo.setText(status, '选择了：' + item + ' (索引 ' + idx + ')');
  });

  yunmo.on('toggled_' + chk, async () => {
    const on = await yunmo.getWidgetChecked(chk);
    await yunmo.setText(status, '勾选状态：' + (on ? '开' : '关'));
  });

  yunmo.on('change_' + input, async () => {
    await yunmo.setText(status, '正在输入…');
  });
}

main().catch((e) => yunmo.log('[demo] 主流程异常: ' + e.message));
