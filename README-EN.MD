# Yunmo Note - A Text Editor Implemented in Python

[中文(简体)](README.MD) | [中文(繁體)](README-CHI.MD) | **English** | [Deutsch](README-GER.MD) | [français](README-FRA.MD) | [italiano](README-ITA.MD) | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | [Português](README-POR.MD) | [한국어](README-KOR.MD)

---

**This version is a refactoring based on the original Yunmo Note**

## Dependencies:
#### To use the syntax checking feature, a Java 21-compatible version is required; to use the plugin feature, a Node.js v24.19.0-compatible version is required; to install plugins that depend on Python third-party libraries, a Python 3.14.0-compatible version is required.
#### The above are verified dependency versions; other versions are not guaranteed to be stable.

## Features

### 1. Syntax Highlighting Support
Supports syntax highlighting for the following file formats:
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
- Batch (bat/cmd)
- Spell checking for all languages supported by Language Tool (including red wavy underline marking of spelling errors)


### 2. Syntax Checking
Syntax checking is provided for the following formats, using different libraries, but mostly tree-sitter:
- JSON - checks syntax validity
- YAML - checks syntax validity
- XML - checks tag matching
- HTML - checks tag matching
- CSS - checks syntax validity
- INI - checks section and key-value pair formatting
- Markdown - checks basic syntax
- htm - reuses HTML
- py - uses ast.parse to check syntax
- js - uses node --check (falls back to bracket heuristics when Node is unavailable)
- vbs
- bat
- qss

### 3. Plugin System
- Supports Node.js (.js/.mjs) plugins (based on the Node.js environment)
- Node.js plugins can add GUI controls, manipulate the editor, and call external Python libraries and Node.js extensions
- Supports .qss style plugins
- Provides plugin management and execution functionality

### 4. User Interface
- Custom dark/default themes
- Find and replace functionality
- Font settings
- Recently opened files list
- Status bar displaying file format and cursor position

### 5. Configuration Management
- Saves and restores window size
- Saves and restores font settings
- Saves and restores theme selection
- Manages recently opened files

### 6. Multilingual UI Localization Support

<details>
<summary>Click to expand / collapse the language list (92 languages in total)</summary>

1. Simplified Chinese (Mainland China)
2. Traditional Chinese (Hong Kong, China)
3. Traditional Chinese (Taiwan, China)
4. Classical Chinese (Huaxia)
5. Old English (Shakespearean English)
6. English (United States)
7. English (United Kingdom, Modern)
8. German (Germany)
9. German (Austria)
10. Russian
11. French
12. Spanish
13. Japanese
14. Korean
15. Finnish
16. Polish
17. Latin
18. Tibetan
19. Arabic
20. Manchu (transliteration)
21. Hmong (White Hmong)
22. Zhuang
23. Zulu
24. Czech (Czech Republic)
25. Swedish (Sweden)
26. Italian (Italy)
27. Portuguese (Brazil)
28. Portuguese (Portugal)
29. Dutch (Netherlands)
30. Turkish (Türkiye)
31. Vietnamese (Vietnam)
32. Hindi (India)
33. Bengali (Bangladesh)
34. Thai (Thailand)
35. Indonesian (Indonesia)
36. Malay (Malaysia)
37. Hebrew (Israel)
38. Persian (Iran)
39. Urdu (Pakistan)
40. Tamil (India)
41. Telugu (India)
42. Lao (Laos)
43. Khmer (Cambodia)
44. Burmese (Myanmar)
45. Sinhala (Sri Lanka)
46. Nepali (Nepal)
47. Punjabi (India)
48. Gujarati (India)
49. Kannada (India)
50. Malayalam (India)
51. Odia (India)
52. Assamese (India)
53. Bhojpuri (India)
54. Sindhi (India)
55. Ukrainian (Ukraine)
56. Romanian (Romania)
57. Hungarian (Hungary)
58. Greek (Greece)
59. Bulgarian (Bulgaria)
60. Serbian (Serbia)
61. Croatian (Croatia)
62. Slovak (Slovakia)
63. Slovenian (Slovenia)
64. Lithuanian (Lithuania)
65. Latvian (Latvia)
66. Estonian (Estonia)
67. Icelandic (Iceland)
68. Maltese (Malta)
69. Irish (Ireland)
70. Welsh (United Kingdom)
71. Scottish Gaelic (United Kingdom)
72. Cornish (United Kingdom)
73. Breton (France)
74. Occitan (France)
75. Corsican (France)
76. Swiss German (Switzerland)
77. Alemannic (Switzerland)
78. Romansh (Switzerland)
79. Frisian (Netherlands)
80. Luxembourgish (Luxembourg)
81. Faroese (Faroe Islands)
82. Greenlandic (Greenland)
83. Samoan (Samoa)
84. Tongan (Tonga)
85. Māori (New Zealand)
86. Tuvaluan (Tuvalu)
87. Inari Sami (Finland)
88. Southern Sami
89. Northern Sami
90. Hawaiian (United States)
91. Cherokee (United States)
92. Wu Chinese (Ningbo)

Note: Among the above translation files, major languages are mostly human-translated, while minority languages use AI translation, using the model: deepseek v4-flash; joke/novelty languages such as Ningbo dialect are purely human-translated.

</details>

### 7. Natural Language Grammar and Spelling Check Support
#### Supports the following languages


| Language | Supported Dialects/Variants |
| :--- | :--- |
| **English (en)** | Australia (AU), Canada (CA), United Kingdom (GB), New Zealand (NZ), South Africa (ZA), United States (US) |
| **German (de)** | Austria (AT), Germany (DE), Switzerland (CH) |
| **French (fr)** | Belgium (BE), Canada (CA), Switzerland (CH) |
| **Portuguese (pt)** | Angola (AO), Brazil (BR), Mozambique (MZ), Portugal (PT) |
| **Spanish (es)** | Supports "voseo" usage |
| **Dutch (nl)** | Belgium (BE) |
| **Catalan (ca)** | Balearic, Valencian |

---

## Plugin Development Guide

### Writing Node.js Plugins

Node.js plugins are written in JavaScript and run in a separate `node` subprocess. Plugins bridge to the main program through the global object `yunmo`, and can:

- Create and manipulate **GUI controls** (added to the plugin panel on the right side of the main window)
- Read/write the current **editor content**, as well as finer-grained selection/cursor/line operations
- Call **external Python libraries** (numpy, openpyxl, requests, ...)
- Use **Node.js extensions** (native `require`: fs, path, http, npm modules, ...)
- Access **session/config**, **system capabilities** (clipboard, environment variables, command execution, opening files and URLs), **filesystem enhancements**, and **integrated UI dialogs** (corresponding permissions must be declared in the plugin header)

#### Plugin Environment

- Node.js must be installed and added to PATH.
- Place plugin files in the `plugins/` folder of the current directory, with the extension `.js` or `.mjs`.
- At plugin runtime, `globalThis.yunmo` is ready to use.

#### Permission Model (Declarative Authorization)

Basic capabilities (editor read/write, control management, `pyImport`, etc.) are open to all plugins by default. **High-privilege capabilities** (config read/write, clipboard, environment variables, command execution, filesystem enhancements, opening files/URLs, integrated UI dialogs) require you to declare `@permission <name>` in the plugin file header before the main process will allow them; undeclared permissions will be denied and return a `missing permission` error.

```javascript
/**
 * Permission declaration example: just comment the permissions you use at the top of the file
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| Permission Name | APIs Allowed |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})` (execute external commands) |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> A fully featured example covering all new APIs and permission declarations can be found in `src/plugins/example_advanced.js`.

#### Example: Basic Node.js Plugin

```javascript
// hello-world.js
// Use Node.js built-in modules (Node.js extensions)
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // Read editor content
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### Example: Adding GUI Controls

Node.js plugins can add controls to the plugin panel on the right side of the main window. Control click events are pushed to the plugin in the form `click_<handle>`.

```javascript
// gui-demo.js
async function main() {
  // Create a label and a button, obtaining control handles
  const status = await yunmo.createWidget('QLabel', { text: 'Please select a file' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Enter content…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Count words' });

  // Place the controls into the plugin panel
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // Listen for button click events (click_<handle>)
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `Entered ${words} words, ${text.length} characters`);
  });
}
main();
```

> Note: `createWidget` returns a control handle; `click_<handle>` corresponds to the control click event name.

Supported control types: `QLabel`, `QPushButton`, `QLineEdit`, `QPlainTextEdit`, `QTextEdit`, `QCheckBox`, `QComboBox`, `QSpinBox`, `QListWidget`.

#### Example: Calling External Python Libraries

```javascript
// python-demo.js
async function main() {
  // Import an external Python library (must be installed)
  const np = await yunmo.pyImport('numpy');

  // Method calls: await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // Attribute access: await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` returns a **lazy chained proxy**: `await obj.attr` gets an attribute, `await obj.method(args)` calls a method; when you need to pass a proxy object as an argument to another Python call, just pass the proxy directly. When an object is no longer needed, you can release the handle with `yunmo.pyRelease(obj._handle)`.

#### Example: New APIs and Permission Declarations

High-privilege APIs require permissions to be declared at the top of the file; the following example demonstrates the use of new capabilities such as editor enhancements, configuration, clipboard, and filesystem (see `src/plugins/example_advanced.js` for a complete example):

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // Editor enhancements (no permission required)
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('Replaced text');

  // Session / config (@permission config)
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // Clipboard (@permission clipboard)
  await yunmo.clipboardWrite('From plugin');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // Filesystem (@permission filesystem)
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('Plugin directory entries: ' + entries.length);

  // Execute external commands / environment variables (requires @permission exec / env respectively)
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### yunmo API Overview

**Basic (no permission required)**

| Method | Description |
| --- | --- |
| `log(...args)` | Output logs |
| `getEditorText()` / `setEditorText(text)` | Read/write editor content |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Selection operations |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Get/position the cursor (block starts from 0) |
| `getBlockCount()` | Total number of lines (blocks) in the document |
| `getLineText(line)` | Read the content of a specified line |
| `getEditorPath()` | Current file path |
| `getCharacterCount()` | Total number of characters in the document |
| `getSelection()` / `setSelection(start, end)` | Read/set selection ({start, end, text}) |
| `insertTextAt(position, text)` | Insert text at a specified document position |
| `getDocumentModified()` / `setDocumentModified(bool)` | Read/set the document "unsaved" flag |
| `createWidget(type, props)` | Create a control, returns a handle (props supports text / placeholder / checked) |
| `setText(handle, text)` / `getText(handle)` | Read/set control text |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | Set/read control properties (enabled / visible / tooltip, etc.) |
| `setWidgetItems(handle, items)` | Set items for QComboBox / QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Read/set the current selected index |
| `getCurrentItemText(handle)` | Read the text of the current selected item |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | Read/set the checked state of QCheckBox |
| `addToLayout(handle, index?)` | Add a control to the plugin panel |
| `clearPluginPanel()` | Clear the controls in the plugin panel |
| `on(name, handler)` / `off(name, handler?)` | Listen for/remove main-process events (such as control click `click_<handle>`, switch `switch_<handle>`, text change `change_<handle>`, toggle `toggled_<handle>`) |
| `showMessage(level, title, text)` | Show a message box (level: info / warning / question / critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Read/set the main window title |
| `getSystemInfo()` | Get system / Python / Node environment information |
| `getPluginInfo()` | Get the current plugin's path, name, and other metadata |
| `getLanguage()` | Get the current UI language code |
| `getCurrentFileFormat()` | Current document format (json / md / html ...) |
| `getAppTitle()` | Main window title |
| `readFile(path)` / `writeFile(path, content)` | Read/write files via the main process (cross-platform) |
| `pyImport(moduleName)` | Import an external Python library, returns a proxy object |
| `pyCall(handle, args)` | Call an imported Python object, returns a raw value or object proxy |
| `pyExecute(code)` | Execute arbitrary Python code, returns `repr` |
| `pyRelease(handle)` | Release an unused Python object handle (reclaim memory) |
| `finish(result)` | Finish the plugin and return a result |

**Requires declared permissions (see the permission model above)**

| Method | Required Permission | Description |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | Read/write application config (returns all when key is omitted) |
| `getRecentFiles()` | `config` | Recently opened files list |
| `clipboardRead()` | `clipboard` | Read the system clipboard |
| `clipboardWrite(text)` | `clipboard` | Write to the system clipboard |
| `getEnv(name?)` | `env` | Read environment variables (returns all when name is omitted) |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | Execute an external command, returns `{code, stdout, stderr}` |
| `listDir(path)` | `filesystem` | List a directory, returns an array of entries (including is_dir / size) |
| `pathExists(path)` | `filesystem` | Check whether a path exists |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | Binary read/write (base64) |
| `appendFile(path, content)` | `filesystem` | Append text |
| `moveFile(src, dst)` | `filesystem` | Move/rename |
| `removeFile(path)` | `filesystem` | Delete a file or directory |
| `openUrl(url)` | `open` | Open a URL with the system default browser |
| `openFile({path, app?})` | `open` | Open a file with the system default program (or a specified app) |
| `openFileDialog({title?, dir?, filter?})` | `ui` | Open file dialog, returns the path (empty string on cancel) |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | Save file dialog, returns the path |
| `inputDialog({title?, label?, default?})` | `ui` | Input dialog, returns `{ok, text}` |
| `showStatusMessage(text, timeout?)` | `ui` | Show a temporary message in the bottom status bar |
| `showAlert({level, title, text})` | `ui` | Show a message box (level: info / warning / critical / question) |

> When a permission is not declared, the protected methods above will Promise `reject`, and the error message will contain `missing permission`.

#### Installing and Using Plugins

1. **Place plugin files**: Put plugin files (.js/.mjs) into the `plugins/` folder of the current directory
2. **Load in the application**:
   - Open Yunmo Note
   - Select "Plugin" → "Load Plugin" from the menu bar
   - Select your plugin file
3. **Execute the plugin**:
   - Select "Plugin" → "Execute Plugin" from the menu bar
   - Select the plugin to execute in the dialog that appears
4. **Manage plugins**:
   - Select "Plugin" → "Plugin Management" from the menu bar
   - You can view, refresh, and delete installed plugins

> Yunmo Note has discontinued support for `.bat` batch plugins and `.vbs` VBScript plugins, retaining only Node.js (.js/.mjs) plugins and .qss style plugins.

#### Plugin Security Notes

1. **Only execute trusted plugins**: Plugins can access your filesystem and network
2. **Inspect the source code**: Be sure to inspect the plugin's source code before executing it
3. **Permission control**: Plugins only gain the corresponding high-privilege capabilities (`config` / `exec` / `filesystem` / `clipboard`, etc.) after declaring them in the file header; basic capabilities are open by default. Before installing plugins from unknown sources, please confirm that their `@permission` declarations match your expectations. Despite declarative authorization, plugins still execute with the system privileges of the user running the program. Do not execute plugins from unknown sources!!!
4. **Sandbox limitations**: Some systems may impose additional security restrictions on script execution

---

## Acknowledgements

- Thanks to [Alibaba Iconfont](https://www.iconfont.cn) for providing free icon resources
- Thanks to [Lanzou Cloud](https://lanzou.com) for providing free file storage services
- Thanks to all sponsors
- Thanks to all testers and users who provided feedback
##### Sponsor Acknowledgement List
###### None at present

---

## Donate
 If you find Yunmo Note helpful, you are welcome to [donate](https://afdian.com/a/hotsmp) to support development.
 Meanwhile, if you have any suggestions or comments, you are also welcome to contact me via [the author's personal email](mailto:liuchimo@outlook.com)

---

## License
###### Apache License 2.0

---

## Legal Statement & Terms and Conditions (T&C)
#### You should read this section before using the binary software of this project or distributing the project source code.

1. This project is licensed under the Apache License 2.0. You should have received a copy of the Apache License 2.0 with this project; if not, please see [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)
2. When you use, copy, modify, or distribute this project in any form (including source code and object code), you shall comply with the terms of the Apache License 2.0.
3. Any dispute arising from or related to this project shall be resolved through friendly negotiation between the parties; if negotiation fails within thirty days from the date one party gives written notice to the other party, either party may file a lawsuit with the people's court with jurisdiction at the place of habitual residence of the current primary maintainer of this project.
4. The conclusion, validity, interpretation, performance, and dispute resolution of this document shall be governed by the laws of the mainland region of the People's Republic of China (excluding the laws of Hong Kong, Macao, and Taiwan).


###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
