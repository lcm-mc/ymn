# Yunmo Note - Ein in Python implementierter Texteditor

[中文(简体)](README.MD) | [中文(繁體)](README-CHI.MD) | [English](README-ENG.MD) | **Deutsch** | [français](README-FRA.MD) | [italiano](README-ITA.MD) | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | [Português](README-POR.MD) | [한국어](README-KOR.MD)

---

**Diese Version ist eine Neufassung (Refactoring) des ursprünglichen Yunmo Note**

## Abhängigkeiten:
#### Um die Syntaxprüfungsfunktion zu nutzen, ist eine Java-21-kompatible Version erforderlich; um die Plugin-Funktion zu nutzen, ist eine Node.js-v24.19.0-kompatible Version erforderlich; um Plugins zu installieren, die von Python-Drittanbieterbibliotheken abhängen, ist eine Python-3.14.0-kompatible Version erforderlich.
#### Die oben genannten Versionen sind verifizierte Abhängigkeitsversionen; für andere Versionen wird keine Stabilität garantiert.

## Funktionen

### 1. Syntaxhervorhebung
Unterstützt Syntaxhervorhebung für die folgenden Dateiformate:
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
- Rechtschreibprüfung für alle von Language Tool unterstützten Sprachen (einschließlich roter Wellenlinien-Markierung von Rechtschreibfehlern)


### 2. Syntaxprüfung
Für die folgenden Formate wird eine Syntaxprüfung bereitgestellt, wobei unterschiedliche Bibliotheken verwendet werden, überwiegend jedoch tree-sitter:
- JSON – prüft die Syntaxgültigkeit
- YAML – prüft die Syntaxgültigkeit
- XML – prüft die Tag-Übereinstimmung
- HTML – prüft die Tag-Übereinstimmung
- CSS – prüft die Syntaxgültigkeit
- INI – prüft Abschnitts- und Schlüssel-Wert-Paar-Formatierung
- Markdown – prüft die grundlegende Syntax
- htm – verwendet HTML wieder
- py – prüft die Syntax mit ast.parse
- js – prüft mit node --check (greift bei fehlendem Node auf Klammer-Heuristiken zurück)
- vbs
- bat
- qss

### 3. Plugin-System
- Unterstützt Node.js-Plugins (.js/.mjs) (basierend auf der Node.js-Umgebung)
- Node.js-Plugins können GUI-Steuerelemente hinzufügen, den Editor bearbeiten sowie externe Python-Bibliotheken und Node.js-Erweiterungen aufrufen
- Unterstützt .qss-Stil-Plugins
- Bietet Plugin-Verwaltung und -Ausführung

### 4. Benutzeroberfläche
- Benutzerdefinierte dunkle/Standard-Themes
- Suchen-und-Ersetzen-Funktion
- Schriftarteinstellungen
- Liste der zuletzt geöffneten Dateien
- Statusleiste mit Dateiformat und Cursorposition

### 5. Konfigurationsverwaltung
- Speichert und stellt die Fenstergröße wieder her
- Speichert und stellt die Schriftarteinstellungen wieder her
- Speichert und stellt die Theme-Auswahl wieder her
- Verwaltet zuletzt geöffnete Dateien

### 6. Mehrsprachige UI-Lokalisierung

<details>
<summary>Klicken zum Aufklappen / Zuklappen der Sprachliste (insgesamt 92 Sprachen)</summary>

1. Vereinfachtes Chinesisch (Festlandchina)
2. Traditionelles Chinesisch (Hongkong, China)
3. Traditionelles Chinesisch (Taiwan, China)
4. Klassisches Chinesisch (Huaxia)
5. Altenglisch (Shakespeare-Englisch)
6. Englisch (Vereinigte Staaten)
7. Englisch (Vereinigtes Königreich, modern)
8. Deutsch (Deutschland)
9. Deutsch (Österreich)
10. Russisch
11. Französisch
12. Spanisch
13. Japanisch
14. Koreanisch
15. Finnisch
16. Polnisch
17. Latein
18. Tibetisch
19. Arabisch
20. Mandschurisch (Transliteration)
21. Hmong (Weißes Hmong)
22. Zhuang
23. Zulu
24. Tschechisch (Tschechien)
25. Schwedisch (Schweden)
26. Italienisch (Italien)
27. Portugiesisch (Brasilien)
28. Portugiesisch (Portugal)
29. Niederländisch (Niederlande)
30. Türkisch (Türkei)
31. Vietnamesisch (Vietnam)
32. Hindi (Indien)
33. Bengalisch (Bangladesch)
34. Thailändisch (Thailand)
35. Indonesisch (Indonesien)
36. Malaiisch (Malaysia)
37. Hebräisch (Israel)
38. Persisch (Iran)
39. Urdu (Pakistan)
40. Tamil (Indien)
41. Telugu (Indien)
42. Lao (Laos)
43. Khmer (Kambodscha)
44. Birmanisch (Myanmar)
45. Singhalesisch (Sri Lanka)
46. Nepali (Nepal)
47. Punjabi (Indien)
48. Gujarati (Indien)
49. Kannada (Indien)
50. Malayalam (Indien)
51. Odia (Indien)
52. Assamesisch (Indien)
53. Bhojpuri (Indien)
54. Sindhi (Indien)
55. Ukrainisch (Ukraine)
56. Rumänisch (Rumänien)
57. Ungarisch (Ungarn)
58. Griechisch (Griechenland)
59. Bulgarisch (Bulgarien)
60. Serbisch (Serbien)
61. Kroatisch (Kroatien)
62. Slowakisch (Slowakei)
63. Slowenisch (Slowenien)
64. Litauisch (Litauen)
65. Lettisch (Lettland)
66. Estnisch (Estland)
67. Isländisch (Island)
68. Maltesisch (Malta)
69. Irisch (Irland)
70. Walisisch (Vereinigtes Königreich)
71. Schottisch-Gälisch (Vereinigtes Königreich)
72. Kornisch (Vereinigtes Königreich)
73. Bretonisch (Frankreich)
74. Okzitanisch (Frankreich)
75. Korsisch (Frankreich)
76. Schweizerdeutsch (Schweiz)
77. Alemannisch (Schweiz)
78. Rätoromanisch (Schweiz)
79. Friesisch (Niederlande)
80. Luxemburgisch (Luxemburg)
81. Färöisch (Färöer)
82. Grönländisch (Grönland)
83. Samoanisch (Samoa)
84. Tongaisch (Tonga)
85. Māori (Neuseeland)
86. Tuvaluisch (Tuvalu)
87. Inari-Sami (Finnland)
88. Südsamisch
89. Nordsamisch
90. Hawaiianisch (Vereinigte Staaten)
91. Cherokee (Vereinigte Staaten)
92. Wu-Chinesisch (Ningbo)

Hinweis: Bei den oben genannten Übersetzungsdateien sind die großen Sprachen überwiegend von Menschen übersetzt, während für kleinere Sprachen KI-Übersetzung verwendet wird, mit dem Modell: deepseek v4-flash; Scherz-/Spaßsprachen wie der Ningbo-Dialekt sind ausschließlich von Menschen übersetzt.

</details>

### 7. Unterstützung für natürliche Grammatik- und Rechtschreibprüfung
#### Unterstützt die folgenden Sprachen


| Sprache | Unterstützte Dialekte/Varianten |
| :--- | :--- |
| **Englisch (en)** | Australien (AU), Kanada (CA), Vereinigtes Königreich (GB), Neuseeland (NZ), Südafrika (ZA), Vereinigte Staaten (US) |
| **Deutsch (de)** | Österreich (AT), Deutschland (DE), Schweiz (CH) |
| **Französisch (fr)** | Belgien (BE), Kanada (CA), Schweiz (CH) |
| **Portugiesisch (pt)** | Angola (AO), Brasilien (BR), Mosambik (MZ), Portugal (PT) |
| **Spanisch (es)** | Unterstützt „voseo“-Verwendung |
| **Niederländisch (nl)** | Belgien (BE) |
| **Katalanisch (ca)** | Balearisch (Balearic), Valencianisch (Valencian) |

---

## Plugin-Entwicklungsleitfaden

### Node.js-Plugins schreiben

Node.js-Plugins werden in JavaScript geschrieben und in einem separaten `node`-Unterprozess ausgeführt. Plugins werden über das globale Objekt `yunmo` mit dem Hauptprogramm verbunden und können:

- **GUI-Steuerelemente** erstellen und manipulieren (werden dem Plugin-Panel rechts im Hauptfenster hinzugefügt)
- Den aktuellen **Editorinhalt** lesen/schreiben sowie feinere Auswahl-/Cursor-/Zeilenoperationen ausführen
- **Externe Python-Bibliotheken** aufrufen (numpy, openpyxl, requests, ...)
- **Node.js-Erweiterungen** verwenden (native `require`: fs, path, http, npm-Module, ...)
- Auf **Sitzung/Konfiguration**, **Systemfähigkeiten** (Zwischenablage, Umgebungsvariablen, Befehlsausführung, Öffnen von Dateien und URLs), **Dateisystem-Erweiterungen** und **integrierte UI-Dialoge** zugreifen (entsprechende Berechtigungen müssen im Plugin-Header deklariert werden)

#### Plugin-Umgebung

- Node.js muss installiert und im PATH enthalten sein.
- Plugin-Dateien im `plugins/`-Ordner des aktuellen Verzeichnisses ablegen, mit der Erweiterung `.js` oder `.mjs`.
- Zur Laufzeit des Plugins ist `globalThis.yunmo` bereit.

#### Berechtigungsmodell (deklarative Autorisierung)

Grundfähigkeiten (Editor-Lese/Schreibzugriff, Steuerelementverwaltung, `pyImport` usw.) sind standardmäßig für alle Plugins offen. **Berechtigungen mit hohen Rechten** (Konfigurations-Lese/Schreibzugriff, Zwischenablage, Umgebungsvariablen, Befehlsausführung, Dateisystem-Erweiterungen, Öffnen von Dateien/URLs, integrierte UI-Dialoge) erfordern, dass du `@permission <Name>` im Plugin-Dateiheader deklarierst, bevor der Hauptprozess sie zulässt; nicht deklarierte Berechtigungen werden verweigert und geben einen `missing permission`-Fehler zurück.

```javascript
/**
 * Beispiel für Berechtigungsdeklaration: Kommentiere einfach die verwendeten Berechtigungen oben in der Datei
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| Berechtigungsname | Erlaubte APIs |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})` (externe Befehle ausführen) |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> Ein vollständiges Beispiel, das alle neuen APIs und Berechtigungsdeklarationen abdeckt, findest du in `src/plugins/example_advanced.js`.

#### Beispiel: Einfaches Node.js-Plugin

```javascript
// hello-world.js
// Node.js-eingebaute Module verwenden (Node.js-Erweiterungen)
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // Editorinhalt lesen
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### Beispiel: GUI-Steuerelemente hinzufügen

Node.js-Plugins können Steuerelemente zum Plugin-Panel rechts im Hauptfenster hinzufügen. Klickereignisse von Steuerelementen werden in der Form `click_<Handle>` an das Plugin übergeben.

```javascript
// gui-demo.js
async function main() {
  // Label und Button erstellen, Steuerelement-Handles erhalten
  const status = await yunmo.createWidget('QLabel', { text: 'Bitte Datei auswählen' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Inhalt eingeben…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Wörter zählen' });

  // Steuerelemente in das Plugin-Panel einfügen
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // Auf Button-Klickereignisse warten (click_<Handle>)
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `${words} Wörter, ${text.length} Zeichen eingegeben`);
  });
}
main();
```

> Hinweis: `createWidget` gibt ein Steuerelement-Handle zurück; `click_<Handle>` entspricht dem Namen des Klickereignisses des Steuerelements.

Unterstützte Steuerelementtypen: `QLabel`, `QPushButton`, `QLineEdit`, `QPlainTextEdit`, `QTextEdit`, `QCheckBox`, `QComboBox`, `QSpinBox`, `QListWidget`.

#### Beispiel: Externe Python-Bibliotheken aufrufen

```javascript
// python-demo.js
async function main() {
  // Externe Python-Bibliothek importieren (muss installiert sein)
  const np = await yunmo.pyImport('numpy');

  // Methodenaufrufe: await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // Attributzugriff: await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` gibt einen **lazy verketteten Proxy** zurück: `await obj.attr` ruft ein Attribut ab, `await obj.method(args)` ruft eine Methode auf; wenn du ein Proxy-Objekt als Argument an einen anderen Python-Aufruf übergeben musst, übergib einfach den Proxy direkt. Wenn ein Objekt nicht mehr benötigt wird, kannst du das Handle mit `yunmo.pyRelease(obj._handle)` freigeben.

#### Beispiel: Neue APIs und Berechtigungsdeklarationen

APIs mit hohen Rechten erfordern, dass Berechtigungen oben in der Datei deklariert werden; das folgende Beispiel zeigt die Verwendung neuer Fähigkeiten wie Editor-Erweiterungen, Konfiguration, Zwischenablage und Dateisystem (ein vollständiges Beispiel findest du in `src/plugins/example_advanced.js`):

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // Editor-Erweiterungen (keine Berechtigung erforderlich)
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('Ersetzter Text');

  // Sitzung / Konfiguration (@permission config)
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // Zwischenablage (@permission clipboard)
  await yunmo.clipboardWrite('Vom Plugin');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // Dateisystem (@permission filesystem)
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('Plugin-Verzeichniseinträge: ' + entries.length);

  // Externe Befehle ausführen / Umgebungsvariablen (erfordert jeweils @permission exec / env)
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### yunmo-API-Übersicht

**Basis (keine Berechtigung erforderlich)**

| Methode | Beschreibung |
| --- | --- |
| `log(...args)` | Logs ausgeben |
| `getEditorText()` / `setEditorText(text)` | Editorinhalt lesen/schreiben |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Auswahloperationen |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Cursor abrufen/positionieren (block beginnt bei 0) |
| `getBlockCount()` | Gesamtzahl der Zeilen (Blöcke) im Dokument |
| `getLineText(line)` | Inhalt einer bestimmten Zeile lesen |
| `getEditorPath()` | Aktueller Dateipfad |
| `getCharacterCount()` | Gesamtzahl der Zeichen im Dokument |
| `getSelection()` / `setSelection(start, end)` | Auswahl lesen/setzen ({start, end, text}) |
| `insertTextAt(position, text)` | Text an einer bestimmten Dokumentposition einfügen |
| `getDocumentModified()` / `setDocumentModified(bool)` | „Ungespeichert“-Markierung des Dokuments lesen/setzen |
| `createWidget(type, props)` | Steuerelement erstellen, gibt ein Handle zurück (props unterstützt text / placeholder / checked) |
| `setText(handle, text)` / `getText(handle)` | Steuerelementtext lesen/setzen |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | Steuerelementeigenschaften setzen/lesen (enabled / visible / tooltip usw.) |
| `setWidgetItems(handle, items)` | Einträge für QComboBox / QListWidget setzen |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Aktuellen ausgewählten Index lesen/setzen |
| `getCurrentItemText(handle)` | Text des aktuell ausgewählten Eintrags lesen |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | Kontrollkästchen-Status von QCheckBox lesen/setzen |
| `addToLayout(handle, index?)` | Steuerelement in das Plugin-Panel einfügen |
| `clearPluginPanel()` | Steuerelemente im Plugin-Panel leeren |
| `on(name, handler)` / `off(name, handler?)` | Auf Hauptprozessereignisse warten/entfernen (z. B. Steuerelement-Klick `click_<handle>`, Umschalten `switch_<handle>`, Textänderung `change_<handle>`, Kontrollkästchen `toggled_<handle>`) |
| `showMessage(level, title, text)` | Meldungsdialog anzeigen (level: info / warning / question / critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Hauptfenstertitel lesen/setzen |
| `getSystemInfo()` | System-/Python-/Node-Umgebungsinformationen abrufen |
| `getPluginInfo()` | Pfad, Name und andere Metadaten des aktuellen Plugins abrufen |
| `getLanguage()` | Aktuellen UI-Sprachcode abrufen |
| `getCurrentFileFormat()` | Aktuelles Dokumentformat (json / md / html ...) |
| `getAppTitle()` | Hauptfenstertitel |
| `readFile(path)` / `writeFile(path, content)` | Dateien über den Hauptprozess lesen/schreiben (plattformübergreifend) |
| `pyImport(moduleName)` | Externe Python-Bibliothek importieren, gibt ein Proxy-Objekt zurück |
| `pyCall(handle, args)` | Importiertes Python-Objekt aufrufen, gibt einen Rohwert oder Objekt-Proxy zurück |
| `pyExecute(code)` | Beliebigen Python-Code ausführen, gibt `repr` zurück |
| `pyRelease(handle)` | Nicht mehr verwendetes Python-Objekt-Handle freigeben (Speicher zurückgewinnen) |
| `finish(result)` | Plugin beenden und ein Ergebnis zurückgeben |

**Erfordert deklarierte Berechtigungen (siehe Berechtigungsmodell oben)**

| Methode | Erforderliche Berechtigung | Beschreibung |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | Anwendungskonfiguration lesen/schreiben (gibt alles zurück, wenn key weggelassen wird) |
| `getRecentFiles()` | `config` | Liste der zuletzt geöffneten Dateien |
| `clipboardRead()` | `clipboard` | Systemzwischenablage lesen |
| `clipboardWrite(text)` | `clipboard` | In die Systemzwischenablage schreiben |
| `getEnv(name?)` | `env` | Umgebungsvariablen lesen (gibt alles zurück, wenn name weggelassen wird) |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | Externen Befehl ausführen, gibt `{code, stdout, stderr}` zurück |
| `listDir(path)` | `filesystem` | Verzeichnis auflisten, gibt ein Array von Einträgen zurück (mit is_dir / size) |
| `pathExists(path)` | `filesystem` | Prüfen, ob ein Pfad existiert |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | Binäres Lesen/Schreiben (base64) |
| `appendFile(path, content)` | `filesystem` | Text anhängen |
| `moveFile(src, dst)` | `filesystem` | Verschieben/Umbenennen |
| `removeFile(path)` | `filesystem` | Datei oder Verzeichnis löschen |
| `openUrl(url)` | `open` | URL mit dem Standardbrowser des Systems öffnen |
| `openFile({path, app?})` | `open` | Datei mit dem Standardprogramm des Systems (oder einer angegebenen App) öffnen |
| `openFileDialog({title?, dir?, filter?})` | `ui` | Dateiöffnungsdialog, gibt den Pfad zurück (leerer String bei Abbruch) |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | Dateispeicherdialog, gibt den Pfad zurück |
| `inputDialog({title?, label?, default?})` | `ui` | Eingabedialog, gibt `{ok, text}` zurück |
| `showStatusMessage(text, timeout?)` | `ui` | Temporäre Meldung in der unteren Statusleiste anzeigen |
| `showAlert({level, title, text})` | `ui` | Meldungsdialog anzeigen (level: info / warning / critical / question) |

> Wenn eine Berechtigung nicht deklariert ist, werden die oben genannten geschützten Methoden das Promise `reject`en, und die Fehlermeldung enthält `missing permission`.

#### Plugins installieren und verwenden

1. **Plugin-Dateien platzieren**: Plugin-Dateien (.js/.mjs) in den `plugins/`-Ordner des aktuellen Verzeichnisses legen
2. **In der Anwendung laden**:
   - Yunmo Note öffnen
   - In der Menüleiste „Plugin“ → „Plugin laden“ auswählen
   - Deine Plugin-Datei auswählen
3. **Plugin ausführen**:
   - In der Menüleiste „Plugin“ → „Plugin ausführen“ auswählen
   - Im erscheinenden Dialog das auszuführende Plugin auswählen
4. **Plugins verwalten**:
   - In der Menüleiste „Plugin“ → „Plugin-Verwaltung“ auswählen
   - Installierte Plugins anzeigen, aktualisieren und löschen

> Yunmo Note hat die Unterstützung für `.bat`-Batch-Plugins und `.vbs`-VBScript-Plugins eingestellt und behält nur Node.js-Plugins (.js/.mjs) und .qss-Stil-Plugins bei.

#### Sicherheitshinweise für Plugins

1. **Nur vertrauenswürdige Plugins ausführen**: Plugins können auf dein Dateisystem und Netzwerk zugreifen
2. **Quellcode prüfen**: Prüfe vor der Ausführung unbedingt den Quellcode des Plugins
3. **Berechtigungskontrolle**: Plugins erhalten die entsprechenden Berechtigungen mit hohen Rechten (`config` / `exec` / `filesystem` / `clipboard` usw.) erst, nachdem sie im Dateiheader deklariert wurden; Grundfähigkeiten sind standardmäßig offen. Bevor du Plugins aus unbekannten Quellen installierst, prüfe bitte, ob ihre `@permission`-Deklarationen deinen Erwartungen entsprechen. Trotz deklarativer Autorisierung werden Plugins weiterhin mit den Systemrechten des Benutzers ausgeführt, der das Programm ausführt. Führe keine Plugins unbekannter Herkunft aus!!!
4. **Sandbox-Einschränkungen**: Einige Systeme können zusätzliche Sicherheitsbeschränkungen für die Skriptausführung auferlegen

---

## Danksagungen

- Danke an [Alibaba Iconfont](https://www.iconfont.cn) für die Bereitstellung kostenloser Icon-Ressourcen
- Danke an [Lanzou Cloud](https://lanzou.com) für die Bereitstellung kostenloser Dateispeicherdienste
- Danke an alle Sponsoren
- Danke an alle Tester und Nutzer, die Feedback gegeben haben
##### Sponsoren-Danksagungsliste
###### Derzeit keine

---

## Spenden
 Wenn du Yunmo Note hilfreich findest, kannst du die Entwicklung gerne [mit einer Spende unterstützen](https://afdian.com/a/hotsmp).
 Wenn du Vorschläge oder Anmerkungen hast, kannst du mich auch gerne über [die persönliche E-Mail des Autors](mailto:liuchimo@outlook.com) kontaktieren

---

## Lizenz
###### Apache License 2.0

---

## Rechtliche Hinweise & Nutzungsbedingungen (T&C)
#### Du solltest diesen Abschnitt lesen, bevor du die Binärsoftware dieses Projekts verwendest oder den Projektquellcode verbreitest.

1. Dieses Projekt ist unter der Apache License 2.0 lizenziert. Du solltest mit diesem Projekt eine Kopie der Apache License 2.0 erhalten haben; falls nicht, siehe [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)
2. Wenn du dieses Projekt in irgendeiner Form (einschließlich Quellcode und Objektcode) verwendest, kopierst, änderst oder verbreitest, musst du die Bedingungen der Apache License 2.0 einhalten.
3. Alle Streitigkeiten, die sich aus oder im Zusammenhang mit diesem Projekt ergeben, sind durch freundschaftliche Verhandlungen zwischen den Parteien beizulegen; wenn innerhalb von dreißig Tagen ab dem Datum, an dem eine Partei der anderen Partei eine schriftliche Mitteilung zukommen lässt, keine Einigung erzielt wird, kann jede Partei eine Klage bei dem Volksgericht mit Zuständigkeit am Ort des gewöhnlichen Aufenthalts des aktuellen Hauptbetreuers dieses Projekts einreichen.
4. Abschluss, Wirksamkeit, Auslegung, Erfüllung und Streitbeilegung dieses Dokuments unterliegen dem Recht des Festlandgebiets der Volksrepublik China (mit Ausnahme des Rechts von Hongkong, Macau und Taiwan).


###### Copyright © LCM_MC 2026. Alle Rechte, die nicht ausdrücklich gewährt werden, sind vorbehalten.
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
