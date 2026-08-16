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
- JavaScript (.js) plugins
- Batch (.bat) plugins
- VBScript (.vbs) plugins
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

JavaScript plugins can run in a Node.js environment, with access to system resources and the network.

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

### Batch Plugin Development (Windows)

#### Sample Batch Plugin
```batch
@echo off
echo Hello from Yunmonote Batch Plugin!
echo Current directory: %CD%
echo Platform: Windows
echo Date: %DATE%
echo Time: %TIME%
dir /b
pause
```

#### Advanced Batch Plugin Example
```batch
@echo off
setlocal enabledelayedexpansion
echo Yunmonote File Backup Plugin
echo ==============================

if "%~1"=="" (
    echo Usage: file-backup.bat ^<source-directory^>
    pause
    exit /b 1
)

set "SOURCE_DIR=%~1"
set "BACKUP_DIR=%SOURCE_DIR%\backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
set "BACKUP_DIR=%BACKUP_DIR: =0%"

echo Source directory: %SOURCE_DIR%
echo Backup directory: %BACKUP_DIR%

if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

for /f "delims=" %%i in ('dir /s /b "%SOURCE_DIR%" ^| findstr /v /i "\\backup_"') do (
    if exist "%%i" (
        set "REL_PATH=%%~pri"
        set "REL_PATH=!REL_PATH:%SOURCE_DIR%=!"
        set "TARGET_DIR=%BACKUP_DIR%!REL_PATH!"
        if not exist "!TARGET_DIR!" mkdir "!TARGET_DIR!"
        copy "%%i" "!TARGET_DIR!" >nul
        echo Copied: %%~nxi
    )
)

echo Backup completed!
pause
```

### VBScript Plugin Development (Windows)

#### Sample VBScript Plugin
```vbscript
' hello-world.vbs
WScript.Echo "Hello from Yunmonote VBScript Plugin!"

Dim objFSO
Set objFSO = CreateObject("Scripting.FileSystemObject")
WScript.Echo "Current directory: " & objFSO.GetAbsolutePathName(".")

Dim objShell
Set objShell = CreateObject("WScript.Shell")
WScript.Echo "Platform: Windows"

Dim objFolder
Set objFolder = objFSO.GetFolder(".")
Dim objFile
WScript.Echo "Files in current directory:"
For Each objFile In objFolder.Files
    WScript.Echo "- " & objFile.Name
Next

WScript.Echo "Plugin execution completed."
WScript.Quit
```

#### Advanced VBScript Plugin Example
```vbscript
' system-info.vbs
Option Explicit

Dim objFSO, objShell, objNetwork
Set objFSO = CreateObject("Scripting.FileSystemObject")
Set objShell = CreateObject("WScript.Shell")
Set objNetwork = CreateObject("WScript.Network")

WScript.Echo "Yunmonote System Information Plugin"
WScript.Echo "====================================="

WScript.Echo "Computer Name: " & objNetwork.ComputerName
WScript.Echo "User Name: " & objNetwork.UserName
WScript.Echo "Operating System: " & GetOSVersion()
WScript.Echo "Available Drives:"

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
objOutputFile.WriteLine "System Information Report"
objOutputFile.WriteLine "Generated on: " & Now
objOutputFile.WriteLine "Computer Name: " & objNetwork.ComputerName
objOutputFile.WriteLine "User Name: " & objNetwork.UserName
objOutputFile.WriteLine "Operating System: " & GetOSVersion()
objOutputFile.Close

WScript.Echo "System information saved to: " & strOutputFile
WScript.Echo "Plugin execution completed."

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
        GetOSVersion = "Unknown (WMI Error)"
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
        FormatSize = lngSize & " bytes"
    End If
End Function
```

### Plugin Installation and Usage

1. **Place plugin file**: Put the plugin file (.js/.bat/.vbs) in the `plugins/` directory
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