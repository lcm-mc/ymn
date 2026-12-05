# 云墨笔记 (Yunmo Note) - 用Python实现的文本编辑器

**中文(简体)** | [中文(繁體)](README-CHI.MD) | [English](README-ENG.MD) | [Deutsch](README-GER.MD) | [français](README-FRA.MD) | [italiano](README-ITA.MD) | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | [Português](README-POR.MD) | [한국어](README-KOR.MD)

---

**此版本基于原云墨笔记进行重构**

## 依赖列表：
#### 使用语法检查功能，则需要Java21兼容版本；使用插件功能，则需要Node.js v24.19.0兼容版本；安装需要依赖Python第三方库的插件，则需安装Python 3.14.0兼容版本
#### 以上是已经过验证的依赖版本，其他的版本不保证其稳定性

## 功能特性

### 1. 语法高亮支持
支持以下文件格式的语法高亮：
- JSON
- YAML
- XML
- HTML
- CSS
- QSS (Qt Style Sheets)
- Markdown (MD)
- INI
- LOG
- DAT
- Python (py)
- JavaScript (js)
- VBScript (vbs)
- 批处理 (bat/cmd)
- 所有Language Tool支持的语言的拼写检查（含拼写错误红色波浪线标记）


### 2. 语法检查功能，使用不同库，但大部分使用tree-sitter
对以下格式提供语法检查：
- JSON - 检查语法有效性
- YAML - 检查语法有效性
- XML - 检查标签匹配
- HTML - 检查标签匹配
- CSS - 检查语法有效性
- INI - 检查节和键值对格式
- Markdown - 检查基本语法
- htm - 复用HTML
- py - 使用 ast.parse 检查语法
- js - 使用 node --check 检查（无 Node 时回退括号启发式）
- vbs
- bat
- qss

### 3. 插件系统
- 支持 Node.js (.js/.mjs) 插件（基于 Node.js 环境）
- Node.js 插件可添加 GUI 控件、操作编辑器、调用外部 Python 库与 Node.js 扩展
- 支持 .qss 样式插件
- 提供插件管理和执行功能

### 4. 用户界面
- 自定义深色/默认主题
- 查找和替换功能
- 字体设置
- 最近打开的文件列表
- 状态栏显示文件格式和光标位置

### 5. 配置管理
- 保存和恢复窗口尺寸
- 保存和恢复字体设置
- 保存和恢复主题选择
- 管理最近打开的文件

### 6. 多语言界面本地化支持

<details>
<summary>点击展开 / 收起语言列表（共 92 种）</summary>

1. 简体中文(中国大陆) 
2. 繁体中文(中国香港) 
3. 繁体中文(中国台湾) 
4. 文言(华夏) 
5. 古英语(莎士比亚英语)
6. 英语(美国) 
7. 英语(英国,现代) 
8. 德语(德国) 
9. 德语(奥地利) 
10. 俄语 
11. 法语 
12. 西班牙语 
13. 日语 
14. 韩语 
15. 芬兰语 
16. 波兰语
17. 拉丁文 
18. 藏文 
19. 阿拉伯语 
20. 满文(转写) 
21. 白苗语 
22. 壮语 
23. 祖鲁语 
24. 捷克语（捷克） 
25. 瑞典语（瑞典） 
26. 意大利语（意大利） 
27. 葡萄牙语（巴西） 
28. 葡萄牙语（葡萄牙） 
29. 荷兰语（荷兰） 
30. 土耳其语（土耳其） 
31. 越南语（越南） 
32. 印地语（印度） 
33. 孟加拉语（孟加拉国） 
34. 泰语（泰国） 
35. 印尼语（印度尼西亚） 
36. 马来语（马来西亚） 
37. 希伯来语（以色列） 
38. 波斯语（伊朗） 
39. 乌尔都语（巴基斯坦） 
40. 泰米尔语（印度） 
41. 泰卢固语（印度） 
42. 老挝语（老挝） 
43. 高棉语（柬埔寨） 
44. 缅甸语（缅甸） 
45. 僧伽罗语（斯里兰卡） 
46. 尼泊尔语（尼泊尔） 
47. 旁遮普语（印度） 
48. 古吉拉特语（印度） 
49. 卡纳达语（印度） 
50. 马拉雅拉姆语（印度） 
51. 奥里亚语（印度） 
52. 阿萨姆语（印度） 
53. 博杰普尔语（印度） 
54. 信德语（印度） 
55. 乌克兰语（乌克兰） 
56. 罗马尼亚语（罗马尼亚） 
57. 匈牙利语（匈牙利） 
58. 希腊语（希腊） 
59. 保加利亚语（保加利亚） 
60. 塞尔维亚语（塞尔维亚） 
61. 克罗地亚语（克罗地亚） 
62. 斯洛伐克语（斯洛伐克） 
63. 斯洛文尼亚语（斯洛文尼亚）
64. 立陶宛语（立陶宛）
65. 拉脱维亚语（拉脱维亚）
66. 爱沙尼亚语（爱沙尼亚）
67. 冰岛语（冰岛）
68. 马耳他语（马耳他）
69. 爱尔兰语（爱尔兰）
70. 威尔士语（英国）
71. 苏格兰盖尔语（英国）
72. 康沃尔语（英国）
73. 布列塔尼语（法国）
74. 奥克西坦语（法国）
75. 科西嘉语（法国）
76. 瑞士德语（瑞士）
77. 阿勒曼尼语（瑞士）
78. 罗曼什语（瑞士）
79. 弗里斯兰语（荷兰）
80. 卢森堡语（卢森堡）
81. 法罗语（法罗群岛）
82. 格陵兰语（格陵兰）
83. 萨摩亚语（萨摩亚）
84. 汤加语（汤加）
85. 毛利语（新西兰）
86. 图瓦卢语（图瓦卢）
87. 伊纳里萨米语（芬兰）
88. 南萨米语
89. 北萨米语
90. 夏威夷语（美国）
91. 切罗基语（美国）
92. 吴语（宁波）

注：以上语言翻译文件中，大众语言基本来自人工翻译，小众语言使用人工智能翻译，使用模型：deepseek v4-flash；宁波话等恶搞整活语言为纯人工翻译

</details>

### 7. 自然语言语法拼写检查支持
#### 支持以下语言


| 语言 | 支持的方言/变体 |
| :--- | :--- |
| **英语 (en)** | 澳大利亚 (AU), 加拿大 (CA), 英国 (GB), 新西兰 (NZ), 南非 (ZA), 美国 (US) |
| **德语 (de)** | 奥地利 (AT), 德国 (DE), 瑞士 (CH) |
| **法语 (fr)** | 比利时 (BE), 加拿大 (CA), 瑞士 (CH) |
| **葡萄牙语 (pt)** | 安哥拉 (AO), 巴西 (BR), 莫桑比克 (MZ), 葡萄牙 (PT) |
| **西班牙语 (es)** | 支持"voseo"用法 |
| **荷兰语 (nl)** | 比利时 (BE) |
| **加泰罗尼亚语 (ca)** | 巴利阿里 (Balearic), 瓦伦西亚 (Valencian) |

---

## 插件编写指南

### Node.js 插件编写

Node.js 插件使用 JavaScript 编写，在独立的 `node` 子进程中运行。插件通过全局对象
`yunmo` 与主程序桥接，可以：

- 创建并操控 **GUI 控件**（添加到主窗口右侧的插件面板）
- 读取 / 写入当前**编辑器内容**，以及更细粒度的选区 / 光标 / 行操作
- 调用**外部 Python 库**（numpy、openpyxl、requests……）
- 使用 **Node.js 扩展**（原生 `require`：fs、path、http、npm 模块……）
- 访问**会话 / 配置**、**系统能力**（剪贴板、环境变量、执行命令、打开文件与 URL）、
  **文件系统增强**与**集成 UI 对话框**（需在插件头部声明对应权限）

#### 插件环境

- 需要已安装 Node.js 并加入 PATH。
- 插件文件放入当前目录的 `plugins/` 文件夹，扩展名为 `.js` 或 `.mjs`。
- 插件运行时 `globalThis.yunmo` 已就绪。

#### 权限模型（声明式授权）

基础能力（编辑器读写、控件管理、`pyImport` 等）默认对所有插件开放。**高权限能力**
（配置读写、剪贴板、环境变量、执行命令、文件系统增强、打开文件/URL、集成 UI 对话框）
需要你在插件文件头部用 `@permission <名称>` 声明，主进程才会放行；未声明会被拒绝并
返回 `missing permission` 错误。

```javascript
/**
 * 权限声明示例：把用到的权限逐个注释在文件头部即可
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| 权限名 | 放行的 API |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})`（执行外部命令） |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> 一个功能完整、覆盖全部新 API 与权限声明的示例见 `src/plugins/example_advanced.js`。

#### 示例：基本的 Node.js 插件

```javascript
// hello-world.js
// 使用 Node.js 内置模块（Node.js 扩展）
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // 读取编辑器内容
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### 示例：添加 GUI 控件

Node.js 插件可以把控件加到主窗口右侧的插件面板中。控件点击事件以
`click_<句柄>` 的形式推送给插件处理。

```javascript
// gui-demo.js
async function main() {
  // 创建标签与按钮，得到控件句柄
  const status = await yunmo.createWidget('QLabel', { text: '请选择文件' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: '输入内容…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: '统计字数' });

  // 把控件放入插件面板
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // 监听按钮点击事件（click_<句柄>）
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `输入了 ${words} 个词，${text.length} 个字符`);
  });
}
main();
```

> 说明：`createWidget` 返回控件句柄；`click_<句柄>` 对应控件点击事件名。

支持创建的控件类型：`QLabel`、`QPushButton`、`QLineEdit`、`QPlainTextEdit`、
`QTextEdit`、`QCheckBox`、`QComboBox`、`QSpinBox`、`QListWidget`。

#### 示例：调用外部 Python 库

```javascript
// python-demo.js
async function main() {
  // 导入外部 Python 库（已安装即可）
  const np = await yunmo.pyImport('numpy');

  // 方法调用：await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // 属性取值：await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` 返回一个**惰性链式代理**：`await obj.attr` 取属性、`await obj.method(args)` 调用方法；
需要把某个代理对象当作参数传给另一个 Python 调用时，直接传该代理即可。
不再使用对象时可用 `yunmo.pyRelease(obj._handle)` 释放句柄。

#### 示例：新增 API 与权限声明

高权限 API 需先在文件头部声明权限；下面例子展示编辑器增强、配置、剪贴板、文件系统
等新增能力的用法（完整示例见 `src/plugins/example_advanced.js`）：

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // 编辑器增强（无需权限）
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('替换后的文本');

  // 会话 / 配置（@permission config）
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // 剪贴板（@permission clipboard）
  await yunmo.clipboardWrite('来自插件');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // 文件系统（@permission filesystem）
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('插件目录条目: ' + entries.length);

  // 执行外部命令 / 环境变量（需分别声明 @permission exec / env）
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### yunmo API 一览

**基础（无需权限）**

| 方法 | 说明 |
| --- | --- |
| `log(...args)` | 输出日志 |
| `getEditorText()` / `setEditorText(text)` | 读取 / 写入编辑器内容 |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | 选区操作 |
| `getCursorPosition()` / `setCursorPosition(block, column)` | 获取 / 定位光标（block 从 0 开始） |
| `getBlockCount()` | 文档总行（块）数 |
| `getLineText(line)` | 读取指定行内容 |
| `getEditorPath()` | 当前文件路径 |
| `getCharacterCount()` | 文档总字符数 |
| `getSelection()` / `setSelection(start, end)` | 读取 / 设置选区（{start, end, text}） |
| `insertTextAt(position, text)` | 在指定文档位置插入文本 |
| `getDocumentModified()` / `setDocumentModified(bool)` | 读取 / 设置文档「未保存」标记 |
| `createWidget(type, props)` | 创建控件，返回句柄（props 支持 text / placeholder / checked） |
| `setText(handle, text)` / `getText(handle)` | 读取 / 设置控件文本 |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | 设置 / 读取控件属性（enabled / visible / tooltip 等） |
| `setWidgetItems(handle, items)` | 为 QComboBox / QListWidget 设置条目 |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | 读取 / 设置当前选中索引 |
| `getCurrentItemText(handle)` | 读取当前选中条目文本 |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | 读取 / 设置 QCheckBox 选中状态 |
| `addToLayout(handle, index?)` | 把控件放入插件面板 |
| `clearPluginPanel()` | 清空插件面板中的控件 |
| `on(name, handler)` / `off(name, handler?)` | 监听 / 移除主进程事件（如控件点击 `click_<handle>`、切换 `switch_<handle>`、文本变更 `change_<handle>`、勾选 `toggled_<handle>`） |
| `showMessage(level, title, text)` | 弹出消息框（level: info / warning / question / critical） |
| `getWindowTitle()` / `setWindowTitle(title)` | 读取 / 设置主窗口标题 |
| `getSystemInfo()` | 获取系统 / Python / Node 环境信息 |
| `getPluginInfo()` | 获取当前插件路径、名称等元信息 |
| `getLanguage()` | 获取当前 UI 语言代码 |
| `getCurrentFileFormat()` | 当前文档格式（json / md / html …） |
| `getAppTitle()` | 主窗口标题 |
| `readFile(path)` / `writeFile(path, content)` | 经主进程读写文件（跨平台） |
| `pyImport(moduleName)` | 导入外部 Python 库，返回代理对象 |
| `pyCall(handle, args)` | 调用已导入的 Python 对象，返回裸值或对象代理 |
| `pyExecute(code)` | 执行任意 Python 代码，返回 `repr` |
| `pyRelease(handle)` | 释放不再使用的 Python 对象句柄（回收内存） |
| `finish(result)` | 结束插件并返回结果 |

**需声明权限（见上方权限模型）**

| 方法 | 所需权限 | 说明 |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | 读取 / 写入应用配置（key 省略时返回全部） |
| `getRecentFiles()` | `config` | 最近打开文件列表 |
| `clipboardRead()` | `clipboard` | 读取系统剪贴板 |
| `clipboardWrite(text)` | `clipboard` | 写入系统剪贴板 |
| `getEnv(name?)` | `env` | 读取环境变量（name 省略时返回全部） |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | 执行外部命令，返回 `{code, stdout, stderr}` |
| `listDir(path)` | `filesystem` | 列目录，返回条目数组（含 is_dir / size） |
| `pathExists(path)` | `filesystem` | 判断路径是否存在 |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | 二进制读写（base64） |
| `appendFile(path, content)` | `filesystem` | 追加写入文本 |
| `moveFile(src, dst)` | `filesystem` | 移动 / 重命名 |
| `removeFile(path)` | `filesystem` | 删除文件或目录 |
| `openUrl(url)` | `open` | 用系统默认浏览器打开 URL |
| `openFile({path, app?})` | `open` | 用系统默认程序（或指定 app）打开文件 |
| `openFileDialog({title?, dir?, filter?})` | `ui` | 打开文件对话框，返回路径（取消返回空串） |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | 保存文件对话框，返回路径 |
| `inputDialog({title?, label?, default?})` | `ui` | 输入框，返回 `{ok, text}` |
| `showStatusMessage(text, timeout?)` | `ui` | 在底部状态栏显示临时消息 |
| `showAlert({level, title, text})` | `ui` | 弹出消息框（level: info / warning / critical / question） |

> 权限未声明时，以上受保护方法会 Promise `reject`，错误信息含 `missing permission`。

#### 插件安装和使用

1. **放置插件文件**：将插件文件 (.js/.mjs) 放入当前目录的 `plugins/` 文件夹
2. **在应用中加载**：
   - 打开云墨笔记
   - 菜单栏选择"插件" → "加载插件"
   - 选择你的插件文件
3. **执行插件**：
   - 菜单栏选择"插件" → "执行插件"
   - 在弹出的对话框中选择要执行的插件
4. **管理插件**：
   - 菜单栏选择"插件" → "插件管理"
   - 可以查看、刷新和删除已安装的插件

> 云墨笔记已取消对 `.bat` 批处理插件与 `.vbs` VBScript 插件的支持，仅保留
> Node.js (.js/.mjs) 插件与 .qss 样式插件。

#### 插件安全注意事项

1. **只执行可信插件**：插件可以访问你的文件系统和网络
2. **检查源代码**：在执行前务必检查插件的源代码
3. **权限控制**：插件在文件头部声明后才会获得对应的高权限能力
   （`config` / `exec` / `filesystem` / `clipboard` 等）；基础能力默认开放。
   安装未知来源插件前，请先确认其 `@permission` 声明是否符合预期。
   尽管有声明式授权，插件仍以运行该程序的用户的系统权限执行，请勿执行来路不明的插件!!!
4. **沙箱限制**：某些系统可能对脚本执行有额外的安全限制

---

## 鸣谢名单

- 感谢[阿里巴巴矢量图标库](https://www.iconfont.cn)提供的免费图标资源
- 感谢[蓝奏云](https://lanzou.com)提供的免费文件存储服务
- 感谢各位赞助者
- 感谢各位测试人员和反馈意见的用户
##### 赞助者感谢名单
###### 暂无

---

## 捐助
 如果你觉得云墨笔记对你有帮助，欢迎[捐助](https://afdian.com/a/hotsmp)支持开发。
 同时如果你有任何建议或意见，也欢迎通过[作者个人邮箱](mailto:liuchimo@outlook.com)告诉我

---

## 许可证
###### Apache License 2.0

---

## 法律声明&使用条款 T&C
#### 使用此项目的二进制软件，或分发项目源码前您应当阅读此条目.

1. 本项目以 Apache License 2.0 授权。您应随本项目收到一份 Apache License 2.0 副本；如果没有，请查看 [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)
2. 您使用、复制、修改或分发本项目的任何形式（包括源代码和目标代码）时，均应遵守 Apache License 2.0 的条款。
3. 因本项目引起的或与本项目有关的任何争议，双方应友好协商解决；自一方书面通知另一方之日起三十日内协商不成的，任何一方均可向本项目当前主要维护者经常居住地有管辖权的人民法院提起诉讼。
4. 本文件的订立、效力、解释、履行及争议解决，均适用中华人民共和国大陆地区法律（不含港澳台地区法律）。


###### 版权所有 © LCM_MC 2026 保留未明确授予的一切权利
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
