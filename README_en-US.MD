# Yunmonote – PyQt6 Text Editor

***Is it really just a text editor?***

### Starting from version 16.3-B1, this project is open-sourced under the WTFPL.

## Changelog
- 2026/08/12
Performance optimizations performed; features with serious issues have been removed and will be added back later.

- 2026/03/15 Added multilingual support, as detailed below. Also fixed the issue where syntax highlighting wasn't updating in real time, added real-time split-screen editing + preview, switched to Python 3.14 for improved performance, and added system theme following by default.
1. Simplified Chinese (Mainland China)
2. Traditional Chinese (Hong Kong)
3. Traditional Chinese (Taiwan)
4. Classical Chinese (Huaxia)
5. English (United States)
6. English (United Kingdom)
7. German (Germany)
8. German (Austria)
9. Russian
10. French
11. Spanish
12. Japanese
13. Korean
14. Finnish
15. Polish

## Features

### 1. Syntax Highlighting
Supports the following file formats:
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
- Other formats will be supported in the future. Programming languages are not currently planned for the short term.

### 2. Syntax Checking
Provides syntax checking for:
- JSON – Validate syntax
- YAML – Validate syntax
- XML – Tag matching
- HTML – Tag matching
- CSS – Validate syntax
- INI – Section and key-value format
- Markdown – Basic syntax
- htm – Reuses HTML checker
- py – Basic level
- qss – Reuses CSS checker

### 3. Plugin System
- Node.js (.js/.mjs) plugins: can add GUI widgets, call external Python libraries and Node.js extensions
- .qss style plugins
- Plugin management and execution

### 4. User Interface
- Custom dark/default theme
- Find and replace functionality
- Font settings
- Recently opened files list
- Status bar showing file format and cursor position

### 5. Configuration Management
- Save and restore window size
- Save and restore font settings
- Save and restore theme selection
- Manage recently opened files

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Windows:
1. Download the installation package (test version is a compressed executable file)
[[Download](https://github.com/LCMLCMLCMLCM/yunmo_note_/releases/latest)]

2. Extract/Launch the installer

3. Launch:
Double-click the shortcut / Run yunmonote.exe

### Linux:
We do not provide a Linux installation package.

1. Clone the repository
```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/ 
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
cd src
python3 main.py
```

### Mac
We do not provide a Mac installation package.

```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
python3 src/main.py
```

## Plugin Development Guide

### JavaScript Plugin Development

The app supports Node.js (.js/.mjs) plugins. They run in a node subprocess and use the global object `yunmo` to: create and control GUI widgets (added to the right-side plugin panel of the main window), read/write the editor content, call external Python libraries (numpy, openpyxl, requests, etc.), and use Node.js extensions (native require: fs, path, http, npm modules).

#### Sample JavaScript Plugin
```javascript
// hello-world.js
console.log("Hello from Yunmonote Plugin!");
console.log("Current working directory:", process.cwd());

// Get command-line arguments (if any)
const args = process.argv.slice(2);
if (args.length > 0) {
    console.log("Arguments passed:", args);
}

// Access system information
const os = require('os');
console.log("Platform:", os.platform());
console.log("Architecture:", os.arch());

// File operations
const fs = require('fs');

fs.readdir('.', (err, files) => {
    if (err) {
        console.error("Error reading directory:", err);
    } else {
        console.log("Files in current directory:");
        files.forEach(file => {
            console.log("- " + file);
        });
    }
});
```

#### Advanced JavaScript Plugin Example
```javascript
// file-processor.js
const fs = require('fs');
const path = require('path');

function processTextFile(inputPath, outputPath) {
    if (!fs.existsSync(inputPath)) {
        console.error(`Input file does not exist: ${inputPath}`);
        return;
    }

    const content = fs.readFileSync(inputPath, 'utf8');
    const processedContent = content.toUpperCase();
    fs.writeFileSync(outputPath, processedContent, 'utf8');
    console.log(`Processed file saved to: ${outputPath}`);
}

if (process.argv.length > 3) {
    const inputFile = process.argv[2];
    const outputFile = process.argv[3];
    processTextFile(inputFile, outputFile);
} else {
    console.log("Usage: node file-processor.js <input-file> <output-file>");
}
```

#### Node.js GUI Widgets

Node.js plugins can add Qt widgets to the right-side plugin panel of the main window, including QLabel, QPushButton, QLineEdit, QPlainTextEdit, QTextEdit, QCheckBox, QComboBox, QSpinBox, and QListWidget. The click event name is `click_<handle>`.

#### GUI Widget Example
```javascript
// gui-demo.js
async function main() {
  const status = await yunmo.createWidget('QLabel', { text: '' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Enter text…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Count' });
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    await yunmo.setText(status, 'Chars: ' + text.length);
  });
}
main();
```

#### Calling External Python Libraries

Node.js plugins can call external Python libraries (numpy, openpyxl, requests, etc.) via `yunmo.pyImport(module)`. It returns a proxy object that can be used to access the library's functions and attributes from JavaScript.

#### Python Library Example
```javascript
// python-demo.js
async function main() {
  const np = await yunmo.pyImport('numpy');
  const arr = np['array']([1, 2, 3, 4, 5]);
  const mean = await arr['mean']();
  yunmo.log('numpy mean = ' + mean);
}
```

#### yunmo API

| Method | Description |
| --- | --- |
| `log(...args)` | Output log |
| `getEditorText()` / `setEditorText(text)` | Read/write editor content |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Selection operations |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Get/set cursor position (block starts at 0) |
| `getBlockCount()` | Total number of lines (blocks) in the document |
| `getLineText(line)` | Read the content of a given line |
| `getEditorPath()` | Current file path |
| `createWidget(type, props)` | Create a widget, returns handle (props: text/placeholder/checked) |
| `setText(handle, text)` / `getText(handle)` | Set/get widget text |
| `setWidgetProperty(handle, prop, value)` | Set widget property (enabled/visible/tooltip etc.) |
| `getWidgetProperty(handle, prop)` | Read a widget property (enabled/visible/tooltip etc.) |
| `setWidgetItems(handle, items)` | Set items of a QComboBox / QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Get/set the current selection index |
| `getCurrentItemText(handle)` | Get the text of the current selected item |
| `addToLayout(handle, index?)` | Place widget into the plugin panel |
| `clearPluginPanel()` | Clear all widgets in the plugin panel |
| `on(name, handler)` | Listen for host events (e.g. widget click `click_<handle>`) |
| `showMessage(level, title, text)` | Show a message box (level: info/warning/question/critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Get/set the main window title |
| `readFile(path)` / `writeFile(path, content)` | Read/write files via the host process (cross-platform) |
| `pyImport(moduleName)` | Import an external Python library, returns a proxy object |
| `pyCall(handle, args)` | Call an imported Python object |
| `pyExecute(code)` | Execute arbitrary Python code, returns repr |
| `finish(result)` | Finish the plugin and return a result |

> **Note:** Yunmo Note no longer supports .bat batch plugins and .vbs VBScript plugins; only Node.js (.js/.mjs) plugins and .qss style plugins are supported.

### Plugin Installation and Usage

1. **Place plugin file**: Put the plugin file (.js/.mjs) in the `plugins/` directory
2. **Load in the application**:
   - Open Yunmonote
   - Menu bar → "Plugins" → "Load Plugin"
   - Select your plugin file
3. **Execute**:
   - Menu bar → "Plugins" → "Execute Plugin"
   - Select the plugin from the dialog
4. **Management**:
   - Menu bar → "Plugins" → "Plugin Management"
   - View, refresh, and delete installed plugins

### Plugin Security Notes

1. **Only run trusted plugins**: Plugins can access your file system and network
2. **Check source code**: Always review plugin source code before execution
3. **Permission control**: Plugins have the system permissions of the user running them
4. **Sandbox restrictions**: Some systems may impose additional security restrictions on script execution

## License

WTFPL License, no additional terms and conditions.