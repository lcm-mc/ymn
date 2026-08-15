# 云墨笔记 (Yunmo Note) - PyQt6 文本编辑器

***真的只是文本编辑器吗?***

### 自版本16.3-B1起，本项目任何代码使用WTFPL开源，而非原有AGPL v3和15.0.0.2的GPL v3！

## 
## 
## 
## 
### 致各位用户
#### 作者有些累了，感谢各位一直以来的支持与喜欢，作者将16.4的发布视频上传到B站后，不确定短期内是否会继续更新此项目

####但是在2027的春节前，各位一定能见到Yunmo Note 17的到来！
####                                                祝，各位生活愉快
####                                                LCM_MC
####                                                2026/8/16
## 
## 
## 
## 
## 更新日志
 -2026/8/12
进行性能优化，删除有严重问题的功能待日后补上
 
 - 2026/3/15 添加多语言支持,具体如下.此外修复无法实时更新高亮的问题,添加实时分屏编辑+预览,换用Python 3.14,提升运行性能.添加默认主题跟随系统的特性.
1. 简体中文(中国大陆)
2. 繁体中文(中国香港)
3. 繁体中文(中国台湾)
4. 文言(华夏)
5. 英语(美国)
6. 英语(英国)
7. 德语(德国)
8. 德语(奥地利)
9. 俄语
10. 法语
11. 西班牙语
12. 日语
13. 韩语
14. 芬兰语
15. 波兰语


## 更新计划:
- 添加更多文件支持
- 添加主题的完全自定义
- 代码语法补全
- 代码块缩进功能
- 可能添加汉语和英语的语法检查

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
- 其他存储格式在后续也会提上日程.目前确认编程语言短期内不会去实现.

### 2. 语法检查功能
对以下格式提供语法检查：
- JSON - 检查语法有效性
- YAML - 检查语法有效性
- XML - 检查标签匹配
- HTML - 检查标签匹配
- CSS - 检查语法有效性
- INI - 检查节和键值对格式
- Markdown - 检查基本语法

### 3. 插件系统
- 支持JavaScript (.js) 插件
- 支持批处理 (.bat) 插件
- 支持VBScript (.vbs) 插件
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

## 安装依赖

```bash
pip install -r requirements.txt
```

主要依赖：
- PyQt6 >= 6.4.0
- PyYAML >= 6.0
- cssutils >= 2.6.0

## 使用方法

### Windows:
1.下载安装包（测试版为可执行文件压缩包）
[[下载](https://github.com/LCMLCMLCMLCM/yunmo_note_/releases/latest)]

2.解压/启动安装包

3.启动：
双击快捷方式启动。/运行yunmonote.exe

### Linux:
我们不提供Linux安装包

1. 克隆仓库
```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/ 
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
cd src
python3 main.py
```

### Mac
我们不提供Mac安装包

```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
python3 src/main.py
```


## 插件编写指南

### JavaScript 插件编写

JavaScript插件可以使用Node.js环境执行，支持访问系统资源和网络。

#### 示例 JavaScript 插件
```javascript
// hello-world.js
console.log("Hello from Yunmo Note Plugin!");
console.log("Current working directory:", process.cwd());

// 获取命令行参数（如果有）
const args = process.argv.slice(2);
if (args.length > 0) {
    console.log("Arguments passed:", args);
}

// 访问系统信息
const os = require('os');
console.log("Platform:", os.platform());
console.log("Architecture:", os.arch());

// 读取/写入文件示例
const fs = require('fs');

// 读取当前目录下的文件列表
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

// 你可以在这里添加任何Node.js支持的功能
// 比如网络请求、文件操作、系统调用等
```

#### 高级 JavaScript 插件示例
```javascript
// file-processor.js - 文件处理插件示例
const fs = require('fs');
const path = require('path');

function processTextFile(inputPath, outputPath) {
    if (!fs.existsSync(inputPath)) {
        console.error(`Input file does not exist: ${inputPath}`);
        return;
    }

    const content = fs.readFileSync(inputPath, 'utf8');
    
    // 在这里实现你的文本处理逻辑
    // 例如：转换为大写、统计字符数、格式化等
    const processedContent = content.toUpperCase();
    
    fs.writeFileSync(outputPath, processedContent, 'utf8');
    console.log(`Processed file saved to: ${outputPath}`);
}

// 使用方法
if (process.argv.length > 3) {
    const inputFile = process.argv[2];
    const outputFile = process.argv[3];
    processTextFile(inputFile, outputFile);
} else {
    console.log("Usage: node file-processor.js <input-file> <output-file>");
    console.log("Example: node file-processor.js sample.txt processed_sample.txt");
}

// 也可以处理当前编辑器中的内容（如果从编辑器内部调用）
console.log("Plugin ready to process files.");
```

### 批处理 (Batch) 插件编写

批处理插件适用于Windows系统，可以执行系统命令和脚本。

#### 示例 Batch 插件
```batch
@echo off
rem hello-world.bat
echo Hello from Yunmo Note Batch Plugin!
echo Current directory: %CD%

rem 显示系统信息
echo Platform: Windows
echo Date: %DATE%
echo Time: %TIME%

rem 列出当前目录文件
dir /b

rem 你可以在这里添加任何Windows命令
rem 例如：文件操作、系统管理、网络命令等
pause
```

#### 高级 Batch 插件示例
```batch
@echo off
rem file-backup.bat - 文件备份插件示例
setlocal enabledelayedexpansion

echo Yunmo Note File Backup Plugin
echo ==============================

rem 检查参数
if "%~1"=="" (
    echo Usage: file-backup.bat ^<source-directory^>
    echo Example: file-backup.bat "C:\MyDocuments"
    pause
    exit /b 1
)

set "SOURCE_DIR=%~1"
set "BACKUP_DIR=%SOURCE_DIR%\backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
set "BACKUP_DIR=%BACKUP_DIR: =0%"

echo Source directory: %SOURCE_DIR%
echo Backup directory: %BACKUP_DIR%

rem 创建备份目录
if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

rem 复制文件（排除备份目录本身）
for /f "delims=" %%i in ('dir /s /b "%SOURCE_DIR%" ^| findstr /v /i "\\backup_"') do (
    if exist "%%i" (
        set "REL_PATH=%%~pri"
        set "REL_PATH=!REL_PATH:%SOURCE_DIR%=!"
        set "TARGET_DIR=%BACKUP_DIR%!REL_PATH!"
        if not exist "!TARGET_DIR!" mkdir "!TARGET_DIR!"
        copy "%%i" "!TARGET_DIR!" >nul
        if !errorlevel! equ 0 (
            echo Copied: %%~nxi
        ) else (
            echo Error copying: %%~nxi
        )
    )
)

echo Backup completed!
pause
```

### VBScript 插件编写

VBScript插件适用于Windows系统，提供更强大的系统自动化功能。

#### 示例 VBScript 插件
```vbscript
' hello-world.vbs
WScript.Echo "Hello from Yunmo Note VBScript Plugin!"

Dim objFSO
Set objFSO = CreateObject("Scripting.FileSystemObject")

WScript.Echo "Current directory: " & objFSO.GetAbsolutePathName(".")

' 获取系统信息
Dim objShell
Set objShell = CreateObject("WScript.Shell")
WScript.Echo "Platform: Windows"

' 列出当前目录文件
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

#### 高级 VBScript 插件示例
```vbscript
' system-info.vbs - 系统信息收集插件
Option Explicit

Dim objFSO, objShell, objNetwork
Set objFSO = CreateObject("Scripting.FileSystemObject")
Set objShell = CreateObject("WScript.Shell")
Set objNetwork = CreateObject("WScript.Network")

WScript.Echo "Yunmo Note System Information Plugin"
WScript.Echo "====================================="

' 基本系统信息
WScript.Echo "Computer Name: " & objNetwork.ComputerName
WScript.Echo "User Name: " & objNetwork.UserName
WScript.Echo "Operating System: " & GetOSVersion()
WScript.Echo "Available Drives:"

' 磁盘信息
Dim objDriveCollection, objDrive
Set objDriveCollection = objFSO.Drives
For Each objDrive In objDriveCollection
    If objDrive.IsReady Then
        WScript.Echo "  " & objDrive.DriveLetter & ":\ - " & FormatSize(objDrive.TotalSize) & " (" & objDrive.DriveType & ")"
    End If
Next

' 写入系统信息到文件
Dim strOutputFile
strOutputFile = "system_info_" & Replace(Replace(Now, "/", ""), ":", "") & ".txt"

Dim objOutputFile
Set objOutputFile = objFSO.CreateTextFile(strOutputFile, True)
objOutputFile.WriteLine "System Information Report"
objOutputFile.WriteLine "Generated on: " & Now
objOutputFile.WriteLine ""
objOutputFile.WriteLine "Computer Name: " & objNetwork.ComputerName
objOutputFile.WriteLine "User Name: " & objNetwork.UserName
objOutputFile.WriteLine "Operating System: " & GetOSVersion()
objOutputFile.Close

WScript.Echo "System information saved to: " & strOutputFile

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

WScript.Echo "Plugin execution completed."
```

### 插件安装和使用

1. **放置插件文件**：将插件文件(.js/.bat/.vbs)放入 `plugins/` 目录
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

### 插件安全注意事项

1. **只执行可信插件**：插件可以访问你的文件系统和网络
2. **检查源代码**：在执行前务必检查插件的源代码
3. **权限控制**：插件具有运行它的用户的系统权限
4. **沙箱限制**：某些系统可能对脚本执行有额外的安全限制

## 许可证

WTFPL 许可证，无任何附加条款

_作者写这个项目写到16.1就变男娘了（悲）还是没逃过图灵的诅咒_