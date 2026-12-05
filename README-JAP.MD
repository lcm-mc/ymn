# Yunmo Note - Python で実装されたテキストエディタ

[中文(简体)](README.MD) | [中文(繁體)](README-CHI.MD) | [English](README-ENG.MD) | [Deutsch](README-GER.MD) | [français](README-FRA.MD) | [italiano](README-ITA.MD) | **日本語** | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | [Português](README-POR.MD) | [한국어](README-KOR.MD)

---

**このバージョンは、元の Yunmo Note をリファクタリングしたものです**

## 依存関係：
#### 構文チェック機能を使用するには、Java 21 互換バージョンが必要です。プラグイン機能を使用するには、Node.js v24.19.0 互換バージョンが必要です。Python サードパーティライブラリに依存するプラグインをインストールするには、Python 3.14.0 互換バージョンが必要です。
#### 上記は検証済みの依存関係バージョンです。その他のバージョンの安定性は保証されません。

## 機能

### 1. 構文ハイライト対応
以下のファイル形式の構文ハイライトをサポートします：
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
- バッチ (bat/cmd)
- Language Tool がサポートするすべての言語のスペルチェック（スペルミスの赤い波線マークを含む）


### 2. 構文チェック機能（異なるライブラリを使用しますが、大部分は tree-sitter）
以下の形式に対して構文チェックを提供します：
- JSON - 構文の有効性をチェック
- YAML - 構文の有効性をチェック
- XML - タグの一致をチェック
- HTML - タグの一致をチェック
- CSS - 構文の有効性をチェック
- INI - セクションとキーと値のペアの形式をチェック
- Markdown - 基本的な構文をチェック
- htm - HTML を再利用
- py - ast.parse で構文をチェック
- js - node --check でチェック（Node がない場合は括弧ヒューリスティックにフォールバック）
- vbs
- bat
- qss

### 3. プラグインシステム
- Node.js (.js/.mjs) プラグインをサポート（Node.js 環境に基づく）
- Node.js プラグインは GUI コントロールの追加、エディタの操作、外部 Python ライブラリと Node.js 拡張の呼び出しが可能
- .qss スタイルプラグインをサポート
- プラグインの管理と実行機能を提供

### 4. ユーザーインターフェース
- カスタムダーク/デフォルトテーマ
- 検索と置換機能
- フォント設定
- 最近開いたファイルのリスト
- ステータスバーにファイル形式とカーソル位置を表示

### 5. 設定管理
- ウィンドウサイズの保存と復元
- フォント設定の保存と復元
- テーマ選択の保存と復元
- 最近開いたファイルの管理

### 6. 多言語 UI ローカライゼーション対応

<details>
<summary>クリックして言語リストを展開 / 折りたたみ（全 92 言語）</summary>

1. 簡体字中国語（中国大陸）
2. 繁体字中国語（中国香港）
3. 繁体字中国語（中国台湾）
4. 漢文（華夏）
5. 古英語（シェイクスピア英語）
6. 英語（アメリカ）
7. 英語（イギリス、現代）
8. ドイツ語（ドイツ）
9. ドイツ語（オーストリア）
10. ロシア語
11. フランス語
12. スペイン語
13. 日本語
14. 韓国語
15. フィンランド語
16. ポーランド語
17. ラテン語
18. チベット語
19. アラビア語
20. 満洲語（転写）
21. モン語（白モン）
22. チワン語
23. ズールー語
24. チェコ語（チェコ）
25. スウェーデン語（スウェーデン）
26. イタリア語（イタリア）
27. ポルトガル語（ブラジル）
28. ポルトガル語（ポルトガル）
29. オランダ語（オランダ）
30. トルコ語（トルコ）
31. ベトナム語（ベトナム）
32. ヒンディー語（インド）
33. ベンガル語（バングラデシュ）
34. タイ語（タイ）
35. インドネシア語（インドネシア）
36. マレー語（マレーシア）
37. ヘブライ語（イスラエル）
38. ペルシア語（イラン）
39. ウルドゥー語（パキスタン）
40. タミル語（インド）
41. テルグ語（インド）
42. ラオ語（ラオス）
43. クメール語（カンボジア）
44. ビルマ語（ミャンマー）
45. シンハラ語（スリランカ）
46. ネパール語（ネパール）
47. パンジャブ語（インド）
48. グジャラート語（インド）
49. カンナダ語（インド）
50. マラヤーラム語（インド）
51. オリヤー語（インド）
52. アッサム語（インド）
53. ボージュプリー語（インド）
54. シンド語（インド）
55. ウクライナ語（ウクライナ）
56. ルーマニア語（ルーマニア）
57. ハンガリー語（ハンガリー）
58. ギリシャ語（ギリシャ）
59. ブルガリア語（ブルガリア）
60. セルビア語（セルビア）
61. クロアチア語（クロアチア）
62. スロバキア語（スロバキア）
63. スロベニア語（スロベニア）
64. リトアニア語（リトアニア）
65. ラトビア語（ラトビア）
66. エストニア語（エストニア）
67. アイスランド語（アイスランド）
68. マルタ語（マルタ）
69. アイルランド語（アイルランド）
70. ウェールズ語（イギリス）
71. スコットランド・ゲール語（イギリス）
72. コーンウォール語（イギリス）
73. ブルトン語（フランス）
74. オック語（フランス）
75. コルシカ語（フランス）
76. スイスドイツ語（スイス）
77. アレマン語（スイス）
78. ロマンシュ語（スイス）
79. フリジア語（オランダ）
80. ルクセンブルク語（ルクセンブルク）
81. フェロー語（フェロー諸島）
82. グリーンランド語（グリーンランド）
83. サモア語（サモア）
84. トンガ語（トンガ）
85. マオリ語（ニュージーランド）
86. ツバル語（ツバル）
87. イナリ・サーミ語（フィンランド）
88. 南サーミ語
89. 北サーミ語
90. ハワイ語（アメリカ）
91. チェロキー語（アメリカ）
92. 呉語（寧波）

注：上記の翻訳ファイルのうち、主要言語は主に人力翻訳であり、少数言語は AI 翻訳を使用しています。使用モデル：deepseek v4-flash。寧波方言などのジョーク・ネタ言語は純粋な人力翻訳です。

</details>

### 7. 自然言語の文法・スペルチェック対応
#### 以下の言語をサポート


| 言語 | サポートする方言/変種 |
| :--- | :--- |
| **英語 (en)** | オーストラリア (AU)、カナダ (CA)、イギリス (GB)、ニュージーランド (NZ)、南アフリカ (ZA)、アメリカ (US) |
| **ドイツ語 (de)** | オーストリア (AT)、ドイツ (DE)、スイス (CH) |
| **フランス語 (fr)** | ベルギー (BE)、カナダ (CA)、スイス (CH) |
| **ポルトガル語 (pt)** | アンゴラ (AO)、ブラジル (BR)、モザンビーク (MZ)、ポルトガル (PT) |
| **スペイン語 (es)** | 「voseo」用法をサポート |
| **オランダ語 (nl)** | ベルギー (BE) |
| **カタルーニャ語 (ca)** | バレアレス (Balearic)、バレンシア (Valencian) |

---

## プラグイン開発ガイド

### Node.js プラグインの作成

Node.js プラグインは JavaScript で記述され、独立した `node` サブプロセスで実行されます。プラグインはグローバルオブジェクト `yunmo` を介してメインプログラムとブリッジし、以下が可能です：

- **GUI コントロール**の作成と操作（メインウィンドウ右側のプラグインパネルに追加）
- 現在の**エディタ内容**の読み取り/書き込み、およびより細かい選択/カーソル/行操作
- **外部 Python ライブラリ**の呼び出し（numpy、openpyxl、requests など）
- **Node.js 拡張**の使用（ネイティブ `require`：fs、path、http、npm モジュールなど）
- **セッション/設定**、**システム機能**（クリップボード、環境変数、コマンド実行、ファイルと URL のオープン）、**ファイルシステム強化**、**統合 UI ダイアログ**へのアクセス（プラグインヘッダーで対応する権限を宣言する必要があります）

#### プラグイン環境

- Node.js がインストールされ、PATH に追加されている必要があります。
- プラグインファイルは現在のディレクトリの `plugins/` フォルダに配置し、拡張子は `.js` または `.mjs` とします。
- プラグイン実行時、`globalThis.yunmo` は準備完了です。

#### 権限モデル（宣言的認可）

基本機能（エディタの読み書き、コントロール管理、`pyImport` など）はデフォルトですべてのプラグインに開放されています。**高権限機能**（設定の読み書き、クリップボード、環境変数、コマンド実行、ファイルシステム強化、ファイル/URL のオープン、統合 UI ダイアログ）は、プラグインファイルのヘッダーで `@permission <名前>` を宣言して初めてメインプロセスが許可します。宣言されていない場合は拒否され、`missing permission` エラーが返されます。

```javascript
/**
 * 権限宣言の例：使用する権限をファイルの先頭にコメントとして記述するだけです
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| 権限名 | 許可される API |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})`（外部コマンドの実行） |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> すべての新 API と権限宣言を網羅した完全な例は `src/plugins/example_advanced.js` にあります。

#### 例：基本的な Node.js プラグイン

```javascript
// hello-world.js
// Node.js 組み込みモジュールの使用（Node.js 拡張）
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // エディタ内容の読み取り
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### 例：GUI コントロールの追加

Node.js プラグインは、メインウィンドウ右側のプラグインパネルにコントロールを追加できます。コントロールのクリックイベントは `click_<ハンドル>` の形式でプラグインにプッシュされます。

```javascript
// gui-demo.js
async function main() {
  // ラベルとボタンを作成し、コントロールハンドルを取得
  const status = await yunmo.createWidget('QLabel', { text: 'ファイルを選択してください' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: '内容を入力…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: '文字数をカウント' });

  // コントロールをプラグインパネルに配置
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // ボタンクリックイベントをリッスン（click_<ハンドル>）
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `${words} 語、${text.length} 文字を入力しました`);
  });
}
main();
```

> 説明：`createWidget` はコントロールハンドルを返します。`click_<ハンドル>` はコントロールのクリックイベント名に対応します。

作成可能なコントロールタイプ：`QLabel`、`QPushButton`、`QLineEdit`、`QPlainTextEdit`、`QTextEdit`、`QCheckBox`、`QComboBox`、`QSpinBox`、`QListWidget`。

#### 例：外部 Python ライブラリの呼び出し

```javascript
// python-demo.js
async function main() {
  // 外部 Python ライブラリのインポート（インストール済みであれば可）
  const np = await yunmo.pyImport('numpy');

  // メソッド呼び出し：await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // 属性取得：await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` は**遅延チェーンプロキシ**を返します：`await obj.attr` で属性を取得し、`await obj.method(args)` でメソッドを呼び出します。プロキシオブジェクトを別の Python 呼び出しの引数として渡す必要がある場合は、そのプロキシを直接渡してください。オブジェクトが不要になったら、`yunmo.pyRelease(obj._handle)` でハンドルを解放できます。

#### 例：新しい API と権限宣言

高権限 API は、ファイルの先頭で権限を宣言する必要があります。以下の例は、エディタ強化、設定、クリップボード、ファイルシステムなどの新機能の使用方法を示しています（完全な例は `src/plugins/example_advanced.js` を参照）：

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // エディタ強化（権限不要）
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('置換後のテキスト');

  // セッション / 設定（@permission config）
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // クリップボード（@permission clipboard）
  await yunmo.clipboardWrite('プラグインから');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // ファイルシステム（@permission filesystem）
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('プラグインディレクトリのエントリ: ' + entries.length);

  // 外部コマンド実行 / 環境変数（それぞれ @permission exec / env の宣言が必要）
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### yunmo API 一覧

**基本（権限不要）**

| メソッド | 説明 |
| --- | --- |
| `log(...args)` | ログを出力 |
| `getEditorText()` / `setEditorText(text)` | エディタ内容の読み取り / 書き込み |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | 選択操作 |
| `getCursorPosition()` / `setCursorPosition(block, column)` | カーソルの取得 / 位置指定（block は 0 から開始） |
| `getBlockCount()` | ドキュメントの総行（ブロック）数 |
| `getLineText(line)` | 指定行の内容を読み取り |
| `getEditorPath()` | 現在のファイルパス |
| `getCharacterCount()` | ドキュメントの総文字数 |
| `getSelection()` / `setSelection(start, end)` | 選択の読み取り / 設定（{start, end, text}） |
| `insertTextAt(position, text)` | 指定したドキュメント位置にテキストを挿入 |
| `getDocumentModified()` / `setDocumentModified(bool)` | ドキュメントの「未保存」フラグの読み取り / 設定 |
| `createWidget(type, props)` | コントロールを作成し、ハンドルを返す（props は text / placeholder / checked をサポート） |
| `setText(handle, text)` / `getText(handle)` | コントロールのテキストの読み取り / 設定 |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | コントロールプロパティの設定 / 読み取り（enabled / visible / tooltip など） |
| `setWidgetItems(handle, items)` | QComboBox / QListWidget の項目を設定 |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | 現在の選択インデックスの読み取り / 設定 |
| `getCurrentItemText(handle)` | 現在選択されている項目のテキストを読み取り |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | QCheckBox のチェック状態の読み取り / 設定 |
| `addToLayout(handle, index?)` | コントロールをプラグインパネルに配置 |
| `clearPluginPanel()` | プラグインパネルのコントロールをクリア |
| `on(name, handler)` / `off(name, handler?)` | メインプロセスイベントのリッスン / 削除（コントロールクリック `click_<handle>`、切り替え `switch_<handle>`、テキスト変更 `change_<handle>`、チェック `toggled_<handle>` など） |
| `showMessage(level, title, text)` | メッセージボックスを表示（level: info / warning / question / critical） |
| `getWindowTitle()` / `setWindowTitle(title)` | メインウィンドウのタイトルの読み取り / 設定 |
| `getSystemInfo()` | システム / Python / Node 環境情報を取得 |
| `getPluginInfo()` | 現在のプラグインのパス、名前などのメタ情報を取得 |
| `getLanguage()` | 現在の UI 言語コードを取得 |
| `getCurrentFileFormat()` | 現在のドキュメント形式（json / md / html …） |
| `getAppTitle()` | メインウィンドウのタイトル |
| `readFile(path)` / `writeFile(path, content)` | メインプロセス経由でファイルを読み書き（クロスプラットフォーム） |
| `pyImport(moduleName)` | 外部 Python ライブラリをインポートし、プロキシオブジェクトを返す |
| `pyCall(handle, args)` | インポート済みの Python オブジェクトを呼び出し、生の値またはオブジェクトプロキシを返す |
| `pyExecute(code)` | 任意の Python コードを実行し、`repr` を返す |
| `pyRelease(handle)` | 不要になった Python オブジェクトハンドルを解放（メモリを回収） |
| `finish(result)` | プラグインを終了し、結果を返す |

**権限宣言が必要（上記の権限モデルを参照）**

| メソッド | 必要な権限 | 説明 |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | アプリ設定の読み取り / 書き込み（key を省略するとすべて返す） |
| `getRecentFiles()` | `config` | 最近開いたファイルのリスト |
| `clipboardRead()` | `clipboard` | システムクリップボードを読み取り |
| `clipboardWrite(text)` | `clipboard` | システムクリップボードに書き込み |
| `getEnv(name?)` | `env` | 環境変数を読み取り（name を省略するとすべて返す） |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | 外部コマンドを実行し、`{code, stdout, stderr}` を返す |
| `listDir(path)` | `filesystem` | ディレクトリを一覧表示し、エントリの配列を返す（is_dir / size を含む） |
| `pathExists(path)` | `filesystem` | パスが存在するかどうかを判定 |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | バイナリ読み書き（base64） |
| `appendFile(path, content)` | `filesystem` | テキストを追記 |
| `moveFile(src, dst)` | `filesystem` | 移動 / 名前変更 |
| `removeFile(path)` | `filesystem` | ファイルまたはディレクトリを削除 |
| `openUrl(url)` | `open` | システムのデフォルトブラウザで URL を開く |
| `openFile({path, app?})` | `open` | システムのデフォルトプログラム（または指定した app）でファイルを開く |
| `openFileDialog({title?, dir?, filter?})` | `ui` | ファイルを開くダイアログ、パスを返す（キャンセル時は空文字列） |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | ファイルを保存するダイアログ、パスを返す |
| `inputDialog({title?, label?, default?})` | `ui` | 入力ダイアログ、`{ok, text}` を返す |
| `showStatusMessage(text, timeout?)` | `ui` | 下部ステータスバーに一時メッセージを表示 |
| `showAlert({level, title, text})` | `ui` | メッセージボックスを表示（level: info / warning / critical / question） |

> 権限が宣言されていない場合、上記の保護されたメソッドは Promise を `reject` し、エラーメッセージに `missing permission` が含まれます。

#### プラグインのインストールと使用

1. **プラグインファイルの配置**：プラグインファイル (.js/.mjs) を現在のディレクトリの `plugins/` フォルダに配置
2. **アプリケーションでの読み込み**：
   - Yunmo Note を開く
   - メニューバーから「プラグイン」→「プラグインを読み込む」を選択
   - プラグインファイルを選択
3. **プラグインの実行**：
   - メニューバーから「プラグイン」→「プラグインを実行」を選択
   - 表示されるダイアログで実行するプラグインを選択
4. **プラグインの管理**：
   - メニューバーから「プラグイン」→「プラグイン管理」を選択
   - インストール済みプラグインの表示、更新、削除が可能

> Yunmo Note は `.bat` バッチプラグインと `.vbs` VBScript プラグインのサポートを終了し、Node.js (.js/.mjs) プラグインと .qss スタイルプラグインのみを保持しています。

#### プラグインのセキュリティに関する注意事項

1. **信頼できるプラグインのみを実行**：プラグインはファイルシステムとネットワークにアクセスできます
2. **ソースコードを確認**：実行前に必ずプラグインのソースコードを確認してください
3. **権限管理**：プラグインはファイルヘッダーで宣言して初めて対応する高権限機能（`config` / `exec` / `filesystem` / `clipboard` など）を取得します。基本機能はデフォルトで開放されています。未知のソースのプラグインをインストールする前に、その `@permission` 宣言が期待どおりであることを確認してください。宣言的認可があっても、プラグインはプログラムを実行しているユーザーのシステム権限で実行されます。出所不明のプラグインを実行しないでください!!!
4. **サンドボックスの制限**：一部のシステムではスクリプト実行に追加のセキュリティ制限が課される場合があります

---

## 謝辞

- 無料のアイコンリソースを提供してくださった[阿里巴巴矢量図標庫](https://www.iconfont.cn)に感謝します
- 無料のファイルストレージサービスを提供してくださった[藍奏雲](https://lanzou.com)に感謝します
- すべてのスポンサーに感謝します
- すべてのテスターとフィードバックを提供してくださったユーザーに感謝します
##### スポンサー感謝リスト
###### 現在ありません

---

## 寄付
 Yunmo Note がお役に立つと思われた方は、[寄付](https://afdian.com/a/hotsmp)で開発を支援していただけると幸いです。
 また、ご提案やご意見がありましたら、[作者の個人メール](mailto:liuchimo@outlook.com)からお知らせください。

---

## ライセンス
###### Apache License 2.0

---

## 法的声明＆利用規約 T&C
#### 本プロジェクトのバイナリソフトウェアを使用する場合、またはプロジェクトのソースコードを配布する場合は、この条項をお読みください。

1. 本プロジェクトは Apache License 2.0 の下でライセンスされています。本プロジェクトとともに Apache License 2.0 のコピーを受け取っているはずです。ない場合は、[https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt) をご覧ください。
2. 本プロジェクトをいかなる形式（ソースコードおよびオブジェクトコードを含む）で使用、コピー、変更、または配布する場合も、Apache License 2.0 の条項を遵守する必要があります。
3. 本プロジェクトに起因する、または本プロジェクトに関連するあらゆる紛争は、双方が友好的な協議によって解決するものとします。一方が他方に書面で通知した日から三十日以内に協議が成立しない場合、いずれの当事者も、本プロジェクトの現在の主要メンテナの常居所地を管轄する人民法院に訴訟を提起することができます。
4. 本文書の締結、効力、解釈、履行および紛争解決は、中華人民共和国大陸地区の法律（香港、マカオ、台湾地区の法律を除く）に準拠します。


###### 著作権 © LCM_MC 2026 明示的に付与されていないすべての権利を留保します
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
