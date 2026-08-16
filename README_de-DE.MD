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
- JavaScript (.js)-Plugins
- Batch (.bat)-Plugins
- VBScript (.vbs)-Plugins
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

JavaScript-Plugins können in der Node.js-Umgebung ausgeführt werden und bieten Zugriff auf Systemressourcen und Netzwerk.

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

### Batch-Plugins (Windows)

#### Beispiel-Batch-Plugin
```batch
@echo off
echo Hallo vom Yunmonote-Batch-Plugin!
echo Aktuelles Verzeichnis: %CD%
echo Plattform: Windows
echo Datum: %DATE%
echo Zeit: %TIME%
dir /b
pause
```

#### Fortgeschrittenes Batch-Plugin
```batch
@echo off
setlocal enabledelayedexpansion
echo Yunmonote Datei-Backup-Plugin
echo ==============================

if "%~1"=="" (
    echo Verwendung: file-backup.bat ^<Quellverzeichnis^>
    pause
    exit /b 1
)

set "SOURCE_DIR=%~1"
set "BACKUP_DIR=%SOURCE_DIR%\backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
set "BACKUP_DIR=%BACKUP_DIR: =0%"

echo Quellverzeichnis: %SOURCE_DIR%
echo Backup-Verzeichnis: %BACKUP_DIR%

if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

for /f "delims=" %%i in ('dir /s /b "%SOURCE_DIR%" ^| findstr /v /i "\\backup_"') do (
    if exist "%%i" (
        set "REL_PATH=%%~pri"
        set "REL_PATH=!REL_PATH:%SOURCE_DIR%=!"
        set "TARGET_DIR=%BACKUP_DIR%!REL_PATH!"
        if not exist "!TARGET_DIR!" mkdir "!TARGET_DIR!"
        copy "%%i" "!TARGET_DIR!" >nul
        echo Kopiert: %%~nxi
    )
)

echo Backup abgeschlossen!
pause
```

### VBScript-Plugins (Windows)

#### Beispiel-VBScript-Plugin
```vbscript
' hello-world.vbs
WScript.Echo "Hallo vom Yunmonote-VBScript-Plugin!"

Dim objFSO
Set objFSO = CreateObject("Scripting.FileSystemObject")
WScript.Echo "Aktuelles Verzeichnis: " & objFSO.GetAbsolutePathName(".")

Dim objShell
Set objShell = CreateObject("WScript.Shell")
WScript.Echo "Plattform: Windows"

Dim objFolder
Set objFolder = objFSO.GetFolder(".")
Dim objFile
WScript.Echo "Dateien im aktuellen Verzeichnis:"
For Each objFile In objFolder.Files
    WScript.Echo "- " & objFile.Name
Next

WScript.Echo "Plugin-Ausführung abgeschlossen."
WScript.Quit
```

#### Fortgeschrittenes VBScript-Plugin
```vbscript
' system-info.vbs
Option Explicit

Dim objFSO, objShell, objNetwork
Set objFSO = CreateObject("Scripting.FileSystemObject")
Set objShell = CreateObject("WScript.Shell")
Set objNetwork = CreateObject("WScript.Network")

WScript.Echo "Yunmonote Systeminformations-Plugin"
WScript.Echo "====================================="

WScript.Echo "Computername: " & objNetwork.ComputerName
WScript.Echo "Benutzername: " & objNetwork.UserName
WScript.Echo "Betriebssystem: " & GetOSVersion()
WScript.Echo "Verfügbare Laufwerke:"

Dim objDriveCollection, objDrive
Set objDriveCollection = objFSO.Drives
For Each objDrive In objDriveCollection
    If objDrive.IsReady Then
        WScript.Echo "  " & objDrive.DriveLetter & ":\ - " & FormatSize(objDrive.TotalSize)
    End If
Next

Dim strOutputFile
strOutputFile = "system_info_" & Replace(Replace(Now, "/", ""), ":", "") & ".txt"

Dim objOutputFile
Set objOutputFile = objFSO.CreateTextFile(strOutputFile, True)
objOutputFile.WriteLine "Systeminformationsbericht"
objOutputFile.WriteLine "Erstellt am: " & Now
objOutputFile.WriteLine "Computername: " & objNetwork.ComputerName
objOutputFile.WriteLine "Benutzername: " & objNetwork.UserName
objOutputFile.WriteLine "Betriebssystem: " & GetOSVersion()
objOutputFile.Close

WScript.Echo "Systeminformationen gespeichert in: " & strOutputFile
WScript.Echo "Plugin-Ausführung abgeschlossen."

Function GetOSVersion()
    On Error Resume Next
    Dim objWMIService, colOS, objOS
    Set objWMIService = GetObject("winmgmts:\\.\root\cimv2")
    Set colOS = objWMIService.ExecQuery("SELECT * FROM Win32_OperatingSystem")
    For Each objOS In colOS
        GetOSVersion = objOS.Caption & " " & objOS.Version
        Exit For
    Next
    If Err.Number <> 0 Then
        GetOSVersion = "Unbekannt (WMI-Fehler)"
        Err.Clear
    End If
End Function

Function FormatSize(lngSize)
    If lngSize > 1099511627776 Then
        FormatSize = Round(lngSize / 1099511627776, 2) & " TB"
    ElseIf lngSize > 1073741824 Then
        FormatSize = Round(lngSize / 1073741824, 2) & " GB"
    ElseIf lngSize > 1048576 Then
        FormatSize = Round(lngSize / 1048576, 2) & " MB"
    ElseIf lngSize > 1024 Then
        FormatSize = Round(lngSize / 1024, 2) & " KB"
    Else
        FormatSize = lngSize & " Bytes"
    End If
End Function
```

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