# Yunmonote – PyQt6-Texteditor

***Wirklich nur ein Texteditor?***

### Ab Version 16.3-B1 wird dieses Projekt unter der WTFPL veröffentlicht.

## Versionshistorie
- 2026/08/12
Leistungsoptimierungen durchgeführt, stark problematische Funktionen entfernt, werden zu einem späteren Zeitpunkt wieder ergänzt.

- 2026/03/15 Mehrsprachigkeit hinzugefügt, siehe unten. Außerdem wurde das Problem behoben, dass die Hervorhebung nicht in Echtzeit aktualisiert wurde. Echtzeit-Split-Editor + Vorschau hinzugefügt, auf Python 3.14 umgestellt, Laufzeitleistung verbessert. Standardmäßige System-Theme-Anpassung hinzugefügt.
1. Vereinfachtes Chinesisch (China, Festland)
2. Traditionelles Chinesisch (Hongkong)
3. Traditionelles Chinesisch (Taiwan)
4. Klassisches Chinesisch (Hua Xia)
5. Englisch (USA)
6. Englisch (Großbritannien)
7. Deutsch (Deutschland)
8. Deutsch (Österreich)
9. Russisch
10. Französisch
11. Spanisch
12. Japanisch
13. Koreanisch
14. Finnisch
15. Polnisch

## Funktionen

### 1. Syntaxhervorhebung
Unterstützte Dateiformate:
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
- Weitere Formate sind geplant. Programmiersprachen werden kurzfristig nicht unterstützt.

### 2. Syntaxprüfung
Folgende Formate werden geprüft:
- JSON – Gültigkeitsprüfung
- YAML – Gültigkeitsprüfung
- XML – Tag-Übereinstimmung
- HTML – Tag-Übereinstimmung
- CSS – Gültigkeitsprüfung
- INI – Abschnitts- und Schlüssel-Wert-Format
- Markdown – Grundlegende Syntax
- htm – Verwendet HTML-Prüfung
- py – Grundlegend
- qss – Verwendet CSS-Prüfung

### 3. Plugin-System
- Node.js-Plugins (.js/.mjs) – können GUI-Widgets zum Plugin-Bereich hinzufügen, Editor-Inhalte lesen/schreiben, externe Python-Bibliotheken aufrufen und Node.js-Erweiterungen nutzen
- QSS-Stil-Plugins (.qss)
- Plugin-Verwaltung und -Ausführung

### 4. Benutzeroberfläche
- Dunkles / Standard-Theme
- Suchen und Ersetzen
- Schrifteinstellungen
- Zuletzt geöffnete Dateien
- Statusleiste mit Dateiformat und Cursorposition

### 5. Konfigurationsverwaltung
- Fenstergröße speichern/wiederherstellen
- Schrifteinstellungen speichern/wiederherstellen
- Theme-Auswahl speichern/wiederherstellen
- Verwaltung zuletzt geöffneter Dateien

## Abhängigkeiten installieren

```bash
pip install -r requirements.txt
```

## Verwendung

### Windows:
1. Installationspaket herunterladen (Testversion als ausführbare ZIP-Datei)
[[Download](https://github.com/LCMLCMLCMLCM/yunmo_note_/releases/latest)]

2. Entpacken / Installationspaket starten

3. Start:
Doppelklick auf Verknüpfung / Ausführen von yunmonote.exe

### Linux:
Wir bieten kein Linux-Installationspaket an.

1. Repository klonen
```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/ 
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
cd src
python3 main.py
```

### Mac
Wir bieten kein Mac-Installationspaket an.

```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
python3 src/main.py
```

## Plugin-Entwicklungsleitfaden

### JavaScript-Plugins

Die App unterstützt Node.js-Plugins (.js/.mjs). Sie laufen in einem Node.js-Unterprozess und verwenden das globale Objekt `yunmo`, um: GUI-Widgets zu erstellen und zu steuern (die im rechten Plugin-Bereich des Hauptfensters hinzugefügt werden), den Editor-Inhalt zu lesen/schreiben, externe Python-Bibliotheken (numpy, openpyxl, requests usw.) aufzurufen und Node.js-Erweiterungen (natives require: fs, path, http, npm-Module) zu nutzen.

#### Beispiel-JavaScript-Plugin
```javascript
// hello-world.js
console.log("Hallo vom Yunmonote-Plugin!");
console.log("Aktuelles Arbeitsverzeichnis:", process.cwd());

// Kommandozeilenargumente abrufen
const args = process.argv.slice(2);
if (args.length > 0) {
    console.log("Übergebene Argumente:", args);
}

// Systeminformationen
const os = require('os');
console.log("Plattform:", os.platform());
console.log("Architektur:", os.arch());

// Dateioperationen
const fs = require('fs');

fs.readdir('.', (err, files) => {
    if (err) {
        console.error("Fehler beim Lesen des Verzeichnisses:", err);
    } else {
        console.log("Dateien im aktuellen Verzeichnis:");
        files.forEach(file => {
            console.log("- " + file);
        });
    }
});
```

#### Fortgeschrittenes JavaScript-Plugin
```javascript
// file-processor.js
const fs = require('fs');
const path = require('path');

function processTextFile(inputPath, outputPath) {
    if (!fs.existsSync(inputPath)) {
        console.error(`Eingabedatei nicht gefunden: ${inputPath}`);
        return;
    }

    const content = fs.readFileSync(inputPath, 'utf8');
    const processedContent = content.toUpperCase();
    fs.writeFileSync(outputPath, processedContent, 'utf8');
    console.log(`Verarbeitete Datei gespeichert unter: ${outputPath}`);
}

if (process.argv.length > 3) {
    const inputFile = process.argv[2];
    const outputFile = process.argv[3];
    processTextFile(inputFile, outputFile);
} else {
    console.log("Verwendung: node file-processor.js <Eingabe> <Ausgabe>");
}
```

### Node.js-Plugin-GUI-Widgets

Plugins können Qt-Widgets zum Plugin-Bereich hinzufügen. Unterstützte Widget-Typen: QLabel, QPushButton, QLineEdit, QPlainTextEdit, QTextEdit, QCheckBox, QComboBox, QSpinBox und QListWidget. Klick-Ereignisse werden über den Ereignisnamen `click_<handle>` abgehört.

#### Beispiel-GUI-Plugin
```javascript
// gui-demo.js
async function main() {
  const status = await yunmo.createWidget('QLabel', { text: '' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Text eingeben…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Zählen' });
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    await yunmo.setText(status, 'Zeichen: ' + text.length);
  });
}
main();
```

### Aufruf externer Python-Bibliotheken

Über `yunmo.pyImport(module)` können Plugins externe Python-Bibliotheken importieren und deren Funktionen aufrufen. Die Funktion gibt ein Proxy-Objekt zurück, über das Python-Funktionen und -Attribute vom Plugin aus genutzt werden können.

#### Beispiel-Python-Bibliothek
```javascript
// python-demo.js
async function main() {
  const np = await yunmo.pyImport('numpy');
  const arr = np['array']([1, 2, 3, 4, 5]);
  const mean = await arr['mean']();
  yunmo.log('numpy mean = ' + mean);
}
main();
```

### yunmo-API-Referenz

| Methode | Beschreibung |
| --- | --- |
| `log(...args)` | Protokollausgabe |
| `getEditorText()` / `setEditorText(text)` | Editor-Inhalt lesen/schreiben |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Auswahloperationen |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Cursorposition abrufen/festlegen (Block beginnt bei 0) |
| `getBlockCount()` | Gesamtzahl der Zeilen (Blöcke) im Dokument |
| `getLineText(line)` | Inhalt einer bestimmten Zeile lesen |
| `getEditorPath()` | Pfad der aktuellen Datei |
| `createWidget(type, props)` | Widget erstellen, gibt einen Handle zurück (props: text/placeholder/checked) |
| `setText(handle, text)` / `getText(handle)` | Widget-Text setzen/abrufen |
| `setWidgetProperty(handle, prop, value)` | Widget-Eigenschaft setzen (enabled/visible/tooltip usw.) |
| `getWidgetProperty(handle, prop)` | Widget-Eigenschaft lesen (enabled/visible/tooltip usw.) |
| `setWidgetItems(handle, items)` | Einträge eines QComboBox/QListWidget setzen |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Aktuellen Auswahlindex abrufen/festlegen |
| `getCurrentItemText(handle)` | Text des aktuell ausgewählten Eintrags abrufen |
| `addToLayout(handle, index?)` | Widget in den Plugin-Bereich einfügen |
| `clearPluginPanel()` | Alle Widgets im Plugin-Bereich löschen |
| `on(name, handler)` | Auf Host-Ereignisse lauschen (z. B. Widget-Klick `click_<handle>`) |
| `showMessage(level, title, text)` | Nachrichtenfeld anzeigen (level: info/warning/question/critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Fenstertitel abrufen/festlegen |
| `readFile(path)` / `writeFile(path, content)` | Dateien über den Host-Prozess lesen/schreiben (plattformunabhängig) |
| `pyImport(moduleName)` | Externe Python-Bibliothek importieren, gibt ein Proxy-Objekt zurück |
| `pyCall(handle, args)` | Ein importiertes Python-Objekt aufrufen |
| `pyExecute(code)` | Beliebigen Python-Code ausführen, gibt repr zurück |
| `finish(result)` | Plugin beenden und ein Ergebnis zurückgeben |

> **Hinweis:** Yunmo Note unterstützt keine .bat-Batch-Plugins und keine .vbs-VBScript-Plugins mehr; unterstützt werden nur noch Node.js-Plugins (.js/.mjs) und QSS-Stil-Plugins (.qss).

### Plugin-Installation und -Nutzung

1. **Plugin-Datei ablegen**: In das `plugins/`-Verzeichnis legen
2. **Laden in der Anwendung**:
   - Yunmonote öffnen
   - Menü "Plugins" → "Plugin laden"
   - Plugin-Datei auswählen
3. **Ausführen**:
   - Menü "Plugins" → "Plugin ausführen"
   - Plugin aus der Liste wählen
4. **Verwaltung**:
   - Menü "Plugins" → "Plugin-Verwaltung"
   - Anzeigen, Aktualisieren, Löschen von Plugins

### Sicherheitshinweise

1. Nur vertrauenswürdige Plugins ausführen (Zugriff auf Dateisystem und Netzwerk)
2. Quellcode vor Ausführung prüfen
3. Plugins haben die Rechte des ausführenden Benutzers
4. Systeme können zusätzliche Sicherheitsbeschränkungen haben

## Lizenz

WTFPL-Lizenz, ohne zusätzliche Bedingungen.