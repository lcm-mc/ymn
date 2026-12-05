# 雲墨筆記 (Yunmo Note) - 用Python實現的文字編輯器

[中文(简体)](README.MD) | **中文(繁體)** | [English](README-ENG.MD) | [Deutsch](README-GER.MD) | [français](README-FRA.MD) | [italiano](README-ITA.MD) | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | [Português](README-POR.MD) | [한국어](README-KOR.MD)

---

**此版本基於原雲墨筆記進行重構**

## 依賴列表：
#### 使用語法檢查功能，則需要Java21相容版本；使用外掛功能，則需要Node.js v24.19.0相容版本；安裝需要依賴Python第三方套件的外掛，則需安裝Python 3.14.0相容版本
#### 以上是已經過驗證的依賴版本，其他的版本不保證其穩定性

## 功能特性

### 1. 語法突顯支援
支援以下檔案格式的語法突顯：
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
- 批次處理 (bat/cmd)
- 所有Language Tool支援的語言的拼字檢查（含拼字錯誤紅色波浪線標記）


### 2. 語法檢查功能，使用不同函式庫，但大部分使用tree-sitter
對以下格式提供語法檢查：
- JSON - 檢查語法有效性
- YAML - 檢查語法有效性
- XML - 檢查標籤匹配
- HTML - 檢查標籤匹配
- CSS - 檢查語法有效性
- INI - 檢查節和鍵值對格式
- Markdown - 檢查基本語法
- htm - 複用HTML
- py - 使用 ast.parse 檢查語法
- js - 使用 node --check 檢查（無 Node 時回退括號啟發式）
- vbs
- bat
- qss

### 3. 外掛系統
- 支援 Node.js (.js/.mjs) 外掛（基於 Node.js 環境）
- Node.js 外掛可新增 GUI 控制項、操作編輯器、呼叫外部 Python 函式庫與 Node.js 擴充
- 支援 .qss 樣式外掛
- 提供外掛管理和執行功能

### 4. 使用者介面
- 自訂深色/預設主題
- 尋找和取代功能
- 字型設定
- 最近開啟的檔案清單
- 狀態列顯示檔案格式和游標位置

### 5. 設定管理
- 儲存和還原視窗尺寸
- 儲存和還原字型設定
- 儲存和還原主題選擇
- 管理最近開啟的檔案

### 6. 多語言介面在地化支援

<details>
<summary>點擊展開 / 收起語言清單（共 92 種）</summary>

1. 簡體中文(中國大陸) 
2. 繁體中文(中國香港) 
3. 繁體中文(中國台灣) 
4. 文言(華夏) 
5. 古英語(莎士比亞英語)
6. 英語(美國) 
7. 英語(英國,現代) 
8. 德語(德國) 
9. 德語(奧地利) 
10. 俄語 
11. 法語 
12. 西班牙語 
13. 日語 
14. 韓語 
15. 芬蘭語 
16. 波蘭語
17. 拉丁文 
18. 藏文 
19. 阿拉伯語 
20. 滿文(轉寫) 
21. 白苗語 
22. 壯語 
23. 祖魯語 
24. 捷克語（捷克） 
25. 瑞典語（瑞典） 
26. 義大利語（義大利） 
27. 葡萄牙語（巴西） 
28. 葡萄牙語（葡萄牙） 
29. 荷蘭語（荷蘭） 
30. 土耳其語（土耳其） 
31. 越南語（越南） 
32. 印地語（印度） 
33. 孟加拉語（孟加拉國） 
34. 泰語（泰國） 
35. 印尼語（印度尼西亞） 
36. 馬來語（馬來西亞） 
37. 希伯來語（以色列） 
38. 波斯語（伊朗） 
39. 烏爾都語（巴基斯坦） 
40. 泰米爾語（印度） 
41. 泰盧固語（印度） 
42. 寮語（寮國） 
43. 高棉語（柬埔寨） 
44. 緬甸語（緬甸） 
45. 僧伽羅語（斯里蘭卡） 
46. 尼泊爾語（尼泊爾） 
47. 旁遮普語（印度） 
48. 古吉拉特語（印度） 
49. 卡納達語（印度） 
50. 馬拉雅拉姆語（印度） 
51. 奧里亞語（印度） 
52. 阿薩姆語（印度） 
53. 博傑普爾語（印度） 
54. 信德語（印度） 
55. 烏克蘭語（烏克蘭） 
56. 羅馬尼亞語（羅馬尼亞） 
57. 匈牙利語（匈牙利） 
58. 希臘語（希臘） 
59. 保加利亞語（保加利亞） 
60. 塞爾維亞語（塞爾維亞） 
61. 克羅埃西亞語（克羅埃西亞） 
62. 斯洛伐克語（斯洛伐克） 
63. 斯洛維尼亞語（斯洛維尼亞）
64. 立陶宛語（立陶宛）
65. 拉脫維亞語（拉脫維亞）
66. 愛沙尼亞語（愛沙尼亞）
67. 冰島語（冰島）
68. 馬爾他語（馬爾他）
69. 愛爾蘭語（愛爾蘭）
70. 威爾斯語（英國）
71. 蘇格蘭蓋爾語（英國）
72. 康瓦爾語（英國）
73. 布列塔尼語（法國）
74. 奧克西坦語（法國）
75. 科西嘉語（法國）
76. 瑞士德語（瑞士）
77. 阿勒曼尼語（瑞士）
78. 羅曼什語（瑞士）
79. 弗里斯蘭語（荷蘭）
80. 盧森堡語（盧森堡）
81. 法羅語（法羅群島）
82. 格陵蘭語（格陵蘭）
83. 薩摩亞語（薩摩亞）
84. 東加語（東加）
85. 毛利語（紐西蘭）
86. 吐瓦魯語（吐瓦魯）
87. 伊納里薩米語（芬蘭）
88. 南薩米語
89. 北薩米語
90. 夏威夷語（美國）
91. 切羅基語（美國）
92. 吳語（寧波）

註：以上語言翻譯檔案中，大眾語言基本來自人工翻譯，小眾語言使用人工智慧翻譯，使用模型：deepseek v4-flash；寧波話等惡搞整活語言為純人工翻譯

</details>

### 7. 自然語言語法拼字檢查支援
#### 支援以下語言


| 語言 | 支援的方言/變體 |
| :--- | :--- |
| **英語 (en)** | 澳大利亞 (AU), 加拿大 (CA), 英國 (GB), 紐西蘭 (NZ), 南非 (ZA), 美國 (US) |
| **德語 (de)** | 奧地利 (AT), 德國 (DE), 瑞士 (CH) |
| **法語 (fr)** | 比利時 (BE), 加拿大 (CA), 瑞士 (CH) |
| **葡萄牙語 (pt)** | 安哥拉 (AO), 巴西 (BR), 莫三比克 (MZ), 葡萄牙 (PT) |
| **西班牙語 (es)** | 支援「voseo」用法 |
| **荷蘭語 (nl)** | 比利時 (BE) |
| **加泰隆尼亞語 (ca)** | 巴利阿里 (Balearic), 瓦倫西亞 (Valencian) |

---

## 外掛編寫指南

### Node.js 外掛編寫

Node.js 外掛使用 JavaScript 編寫，在獨立的 `node` 子程序中執行。外掛透過全域物件
`yunmo` 與主程式橋接，可以：

- 建立並操控 **GUI 控制項**（新增到主視窗右側的外掛面板）
- 讀取 / 寫入目前**編輯器內容**，以及更細粒度的選取 / 游標 / 行操作
- 呼叫**外部 Python 函式庫**（numpy、openpyxl、requests……）
- 使用 **Node.js 擴充**（原生 `require`：fs、path、http、npm 模組……）
- 存取**工作階段 / 設定**、**系統能力**（剪貼簿、環境變數、執行命令、開啟檔案與 URL）、
  **檔案系統增強**與**整合 UI 對話方塊**（需在外掛標頭宣告對應權限）

#### 外掛環境

- 需要已安裝 Node.js 並加入 PATH。
- 外掛檔案放入目前目錄的 `plugins/` 資料夾，副檔名為 `.js` 或 `.mjs`。
- 外掛執行時 `globalThis.yunmo` 已就緒。

#### 權限模型（宣告式授權）

基礎能力（編輯器讀寫、控制項管理、`pyImport` 等）預設對所有外掛開放。**高權限能力**
（設定讀寫、剪貼簿、環境變數、執行命令、檔案系統增強、開啟檔案/URL、整合 UI 對話方塊）
需要你在外掛檔案標頭用 `@permission <名稱>` 宣告，主程序才會放行；未宣告會被拒絕並
傳回 `missing permission` 錯誤。

```javascript
/**
 * 權限宣告範例：把用到的權限逐個註解在檔案標頭即可
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| 權限名 | 放行的 API |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})`（執行外部命令） |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> 一個功能完整、涵蓋全部新 API 與權限宣告的範例見 `src/plugins/example_advanced.js`。

#### 範例：基本的 Node.js 外掛

```javascript
// hello-world.js
// 使用 Node.js 內建模組（Node.js 擴充）
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // 讀取編輯器內容
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### 範例：新增 GUI 控制項

Node.js 外掛可以把控制項加到主視窗右側的外掛面板中。控制項點擊事件以
`click_<代號>` 的形式推送給外掛處理。

```javascript
// gui-demo.js
async function main() {
  // 建立標籤與按鈕，取得控制項代號
  const status = await yunmo.createWidget('QLabel', { text: '請選擇檔案' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: '輸入內容…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: '統計字數' });

  // 把控制項放入外掛面板
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // 監聽按鈕點擊事件（click_<代號>）
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `輸入了 ${words} 個詞，${text.length} 個字元`);
  });
}
main();
```

> 說明：`createWidget` 傳回控制項代號；`click_<代號>` 對應控制項點擊事件名。

支援建立的控制項類型：`QLabel`、`QPushButton`、`QLineEdit`、`QPlainTextEdit`、
`QTextEdit`、`QCheckBox`、`QComboBox`、`QSpinBox`、`QListWidget`。

#### 範例：呼叫外部 Python 函式庫

```javascript
// python-demo.js
async function main() {
  // 匯入外部 Python 函式庫（已安裝即可）
  const np = await yunmo.pyImport('numpy');

  // 方法呼叫：await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // 屬性取值：await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` 傳回一個**惰性鏈式代理**：`await obj.attr` 取屬性、`await obj.method(args)` 呼叫方法；
需要把某個代理物件當作參數傳給另一個 Python 呼叫時，直接傳該代理即可。
不再使用物件時可用 `yunmo.pyRelease(obj._handle)` 釋放代號。

#### 範例：新增 API 與權限宣告

高權限 API 需先在檔案標頭宣告權限；下面例子展示編輯器增強、設定、剪貼簿、檔案系統
等新增能力的用法（完整範例見 `src/plugins/example_advanced.js`）：

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // 編輯器增強（無需權限）
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('取代後文字');

  // 工作階段 / 設定（@permission config）
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // 剪貼簿（@permission clipboard）
  await yunmo.clipboardWrite('來自外掛');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // 檔案系統（@permission filesystem）
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('外掛目錄項目: ' + entries.length);

  // 執行外部命令 / 環境變數（需分別宣告 @permission exec / env）
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### yunmo API 一覽

**基礎（無需權限）**

| 方法 | 說明 |
| --- | --- |
| `log(...args)` | 輸出日誌 |
| `getEditorText()` / `setEditorText(text)` | 讀取 / 寫入編輯器內容 |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | 選取操作 |
| `getCursorPosition()` / `setCursorPosition(block, column)` | 取得 / 定位游標（block 從 0 開始） |
| `getBlockCount()` | 文件總行（區塊）數 |
| `getLineText(line)` | 讀取指定行內容 |
| `getEditorPath()` | 目前檔案路徑 |
| `getCharacterCount()` | 文件總字元數 |
| `getSelection()` / `setSelection(start, end)` | 讀取 / 設定選取（{start, end, text}） |
| `insertTextAt(position, text)` | 在指定文件位置插入文字 |
| `getDocumentModified()` / `setDocumentModified(bool)` | 讀取 / 設定文件「未儲存」標記 |
| `createWidget(type, props)` | 建立控制項，傳回代號（props 支援 text / placeholder / checked） |
| `setText(handle, text)` / `getText(handle)` | 讀取 / 設定控制項文字 |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | 設定 / 讀取控制項屬性（enabled / visible / tooltip 等） |
| `setWidgetItems(handle, items)` | 為 QComboBox / QListWidget 設定項目 |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | 讀取 / 設定目前選取索引 |
| `getCurrentItemText(handle)` | 讀取目前選取項目文字 |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | 讀取 / 設定 QCheckBox 勾選狀態 |
| `addToLayout(handle, index?)` | 把控制項放入外掛面板 |
| `clearPluginPanel()` | 清空外掛面板中的控制項 |
| `on(name, handler)` / `off(name, handler?)` | 監聽 / 移除主程序事件（如控制項點擊 `click_<handle>`、切換 `switch_<handle>`、文字變更 `change_<handle>`、勾選 `toggled_<handle>`） |
| `showMessage(level, title, text)` | 彈出訊息方塊（level: info / warning / question / critical） |
| `getWindowTitle()` / `setWindowTitle(title)` | 讀取 / 設定主視窗標題 |
| `getSystemInfo()` | 取得系統 / Python / Node 環境資訊 |
| `getPluginInfo()` | 取得目前外掛路徑、名稱等中繼資訊 |
| `getLanguage()` | 取得目前 UI 語言代碼 |
| `getCurrentFileFormat()` | 目前文件格式（json / md / html …） |
| `getAppTitle()` | 主視窗標題 |
| `readFile(path)` / `writeFile(path, content)` | 經主程序讀寫檔案（跨平台） |
| `pyImport(moduleName)` | 匯入外部 Python 函式庫，傳回代理物件 |
| `pyCall(handle, args)` | 呼叫已匯入的 Python 物件，傳回裸值或物件代理 |
| `pyExecute(code)` | 執行任意 Python 程式碼，傳回 `repr` |
| `pyRelease(handle)` | 釋放不再使用的 Python 物件代號（回收記憶體） |
| `finish(result)` | 結束外掛並傳回結果 |

**需宣告權限（見上方權限模型）**

| 方法 | 所需權限 | 說明 |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | 讀取 / 寫入應用程式設定（key 省略時傳回全部） |
| `getRecentFiles()` | `config` | 最近開啟檔案清單 |
| `clipboardRead()` | `clipboard` | 讀取系統剪貼簿 |
| `clipboardWrite(text)` | `clipboard` | 寫入系統剪貼簿 |
| `getEnv(name?)` | `env` | 讀取環境變數（name 省略時傳回全部） |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | 執行外部命令，傳回 `{code, stdout, stderr}` |
| `listDir(path)` | `filesystem` | 列出目錄，傳回項目陣列（含 is_dir / size） |
| `pathExists(path)` | `filesystem` | 判斷路徑是否存在 |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | 二進位讀寫（base64） |
| `appendFile(path, content)` | `filesystem` | 追加寫入文字 |
| `moveFile(src, dst)` | `filesystem` | 移動 / 重新命名 |
| `removeFile(path)` | `filesystem` | 刪除檔案或目錄 |
| `openUrl(url)` | `open` | 用系統預設瀏覽器開啟 URL |
| `openFile({path, app?})` | `open` | 用系統預設程式（或指定 app）開啟檔案 |
| `openFileDialog({title?, dir?, filter?})` | `ui` | 開啟檔案對話方塊，傳回路徑（取消傳回空字串） |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | 儲存檔案對話方塊，傳回路徑 |
| `inputDialog({title?, label?, default?})` | `ui` | 輸入方塊，傳回 `{ok, text}` |
| `showStatusMessage(text, timeout?)` | `ui` | 在底部狀態列顯示暫時訊息 |
| `showAlert({level, title, text})` | `ui` | 彈出訊息方塊（level: info / warning / critical / question） |

> 權限未宣告時，以上受保護方法會 Promise `reject`，錯誤訊息含 `missing permission`。

#### 外掛安裝和使用

1. **放置外掛檔案**：將外掛檔案 (.js/.mjs) 放入目前目錄的 `plugins/` 資料夾
2. **在應用程式中載入**：
   - 開啟雲墨筆記
   - 功能表列選擇「外掛」→「載入外掛」
   - 選擇你的外掛檔案
3. **執行外掛**：
   - 功能表列選擇「外掛」→「執行外掛」
   - 在彈出的對話方塊中選擇要執行的外掛
4. **管理外掛**：
   - 功能表列選擇「外掛」→「外掛管理」
   - 可以檢視、重新整理和刪除已安裝的外掛

> 雲墨筆記已取消對 `.bat` 批次外掛與 `.vbs` VBScript 外掛的支援，僅保留
> Node.js (.js/.mjs) 外掛與 .qss 樣式外掛。

#### 外掛安全注意事項

1. **只執行可信外掛**：外掛可以存取你的檔案系統和網路
2. **檢查原始碼**：在執行前務必檢查外掛的原始碼
3. **權限控制**：外掛在檔案標頭宣告後才會取得對應的高權限能力
   （`config` / `exec` / `filesystem` / `clipboard` 等）；基礎能力預設開放。
   安裝未知來源外掛前，請先確認其 `@permission` 宣告是否符合預期。
   儘管有宣告式授權，外掛仍以執行該程式的使用者的系統權限執行，請勿執行來路不明的外掛!!!
4. **沙箱限制**：某些系統可能對指令碼執行有額外的安全限制

---

## 鳴謝名單

- 感謝[阿里巴巴矢量圖示庫](https://www.iconfont.cn)提供的免費圖示資源
- 感謝[藍奏雲](https://lanzou.com)提供的免費檔案儲存服務
- 感謝各位贊助者
- 感謝各位測試人員和回饋意見的使用者
##### 贊助者感謝名單
###### 暫無

---

## 捐助
 如果你覺得雲墨筆記對你有幫助，歡迎[捐助](https://afdian.com/a/hotsmp)支持開發。
 同時如果你有任何建議或意見，也歡迎透過[作者個人信箱](mailto:liuchimo@outlook.com)告訴我

---

## 授權條款
###### Apache License 2.0

---

## 法律聲明&使用條款 T&C
#### 使用此專案的二進位軟體，或散布專案原始碼前您應當閱讀此條目.

1. 本專案以 Apache License 2.0 授權。您應隨本專案收到一份 Apache License 2.0 副本；如果沒有，請查看 [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)
2. 您使用、複製、修改或散布本專案的任何形式（包括原始碼和目的碼）時，均應遵守 Apache License 2.0 的條款。
3. 因本專案引起的或與本專案有關的任何爭議，雙方應友好協商解決；自一方書面通知另一方之日起三十日內協商不成的，任何一方均可向本專案目前主要維護者經常居住地有管轄權的人民法院提起訴訟。
4. 本檔案的訂立、效力、解釋、履行及爭議解決，均適用中華人民共和國大陸地區法律（不含港澳台地區法律）。


###### 版權所有 © LCM_MC 2026 保留未明確授予的一切權利
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
