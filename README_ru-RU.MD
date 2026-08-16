# Yunmonote – Текстовый редактор на PyQt6

***Действительно ли это просто текстовый редактор?***

### Начиная с версии 16.3-B1, этот проект распространяется под лицензией WTFPL.

## Журнал изменений
- 2026/08/12
Проведена оптимизация производительности; удалены функции с серьёзными проблемами, которые будут добавлены позже.

- 2026/03/15 Добавлена поддержка нескольких языков, как указано ниже. Также исправлена проблема с обновлением подсветки в реальном времени, добавлен режим раздельного экрана для редактирования + предпросмотр в реальном времени, выполнен переход на Python 3.14 для повышения производительности, добавлено автоматическое следование системной теме.
1. Упрощённый китайский (материковый Китай)
2. Традиционный китайский (Гонконг)
3. Традиционный китайский (Тайвань)
4. Классический китайский (Хуася)
5. Английский (США)
6. Английский (Великобритания)
7. Немецкий (Германия)
8. Немецкий (Австрия)
9. Русский
10. Французский
11. Испанский
12. Японский
13. Корейский
14. Финский
15. Польский

## Возможности

### 1. Подсветка синтаксиса
Поддерживаемые форматы файлов:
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
- Другие форматы будут добавлены в будущем. Поддержка языков программирования в ближайшее время не планируется.

### 2. Проверка синтаксиса
Выполняется проверка синтаксиса для:
- JSON – Проверка корректности
- YAML – Проверка корректности
- XML – Соответствие тегов
- HTML – Соответствие тегов
- CSS – Проверка корректности
- INI – Формат секций и пар ключ-значение
- Markdown – Базовая синтаксическая проверка
- htm – Использует проверку HTML
- py – Базовый уровень
- qss – Использует проверку CSS

### 3. Система плагинов
- Плагины на JavaScript (.js)
- Плагины на Batch (.bat)
- Плагины на VBScript (.vbs)
- Управление и выполнение плагинов

### 4. Пользовательский интерфейс
- Пользовательская тёмная/стандартная тема
- Поиск и замена
- Настройки шрифта
- Список недавно открытых файлов
- Строка состояния с отображением формата файла и позиции курсора

### 5. Управление конфигурацией
- Сохранение и восстановление размера окна
- Сохранение и восстановление настроек шрифта
- Сохранение и восстановление выбранной темы
- Управление списком недавно открытых файлов

## Установка зависимостей

```bash
pip install -r requirements.txt
```

## Использование

### Windows:
1. Скачать установочный пакет (тестовая версия — сжатый исполняемый файл)
[[Скачать](https://github.com/LCMLCMLCMLCM/yunmo_note_/releases/latest)]

2. Распаковать / Запустить установщик

3. Запуск:
Дважды щёлкнуть по ярлыку / Запустить yunmonote.exe

### Linux:
Мы не предоставляем установочный пакет для Linux.

1. Клонировать репозиторий
```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/ 
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
cd src
python3 main.py
```

### Mac
Мы не предоставляем установочный пакет для Mac.

```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
python3 src/main.py
```

## Руководство по разработке плагинов

### Разработка плагинов на JavaScript

Плагины на JavaScript могут выполняться в среде Node.js с доступом к системным ресурсам и сети.

#### Пример плагина на JavaScript
```javascript
// hello-world.js
console.log("Привет от плагина Yunmonote!");
console.log("Текущая рабочая директория:", process.cwd());

// Получение аргументов командной строки (если есть)
const args = process.argv.slice(2);
if (args.length > 0) {
    console.log("Переданные аргументы:", args);
}

// Доступ к системной информации
const os = require('os');
console.log("Платформа:", os.platform());
console.log("Архитектура:", os.arch());

// Работа с файлами
const fs = require('fs');

fs.readdir('.', (err, files) => {
    if (err) {
        console.error("Ошибка чтения директории:", err);
    } else {
        console.log("Файлы в текущей директории:");
        files.forEach(file => {
            console.log("- " + file);
        });
    }
});
```

#### Расширенный пример плагина на JavaScript
```javascript
// file-processor.js
const fs = require('fs');
const path = require('path');

function processTextFile(inputPath, outputPath) {
    if (!fs.existsSync(inputPath)) {
        console.error(`Входной файл не существует: ${inputPath}`);
        return;
    }

    const content = fs.readFileSync(inputPath, 'utf8');
    const processedContent = content.toUpperCase();
    fs.writeFileSync(outputPath, processedContent, 'utf8');
    console.log(`Обработанный файл сохранён: ${outputPath}`);
}

if (process.argv.length > 3) {
    const inputFile = process.argv[2];
    const outputFile = process.argv[3];
    processTextFile(inputFile, outputFile);
} else {
    console.log("Использование: node file-processor.js <входной-файл> <выходной-файл>");
}
```

### Разработка плагинов на Batch (Windows)

#### Пример плагина на Batch
```batch
@echo off
echo Привет от Batch-плагина Yunmonote!
echo Текущая директория: %CD%
echo Платформа: Windows
echo Дата: %DATE%
echo Время: %TIME%
dir /b
pause
```

#### Расширенный пример плагина на Batch
```batch
@echo off
setlocal enabledelayedexpansion
echo Плагин резервного копирования Yunmonote
echo ========================================

if "%~1"=="" (
    echo Использование: file-backup.bat ^<исходная-директория^>
    pause
    exit /b 1
)

set "SOURCE_DIR=%~1"
set "BACKUP_DIR=%SOURCE_DIR%\backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
set "BACKUP_DIR=%BACKUP_DIR: =0%"

echo Исходная директория: %SOURCE_DIR%
echo Директория резервной копии: %BACKUP_DIR%

if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

for /f "delims=" %%i in ('dir /s /b "%SOURCE_DIR%" ^| findstr /v /i "\\backup_"') do (
    if exist "%%i" (
        set "REL_PATH=%%~pri"
        set "REL_PATH=!REL_PATH:%SOURCE_DIR%=!"
        set "TARGET_DIR=%BACKUP_DIR%!REL_PATH!"
        if not exist "!TARGET_DIR!" mkdir "!TARGET_DIR!"
        copy "%%i" "!TARGET_DIR!" >nul
        echo Скопировано: %%~nxi
    )
)

echo Резервное копирование завершено!
pause
```

### Разработка плагинов на VBScript (Windows)

#### Пример плагина на VBScript
```vbscript
' hello-world.vbs
WScript.Echo "Привет от VBScript-плагина Yunmonote!"

Dim objFSO
Set objFSO = CreateObject("Scripting.FileSystemObject")
WScript.Echo "Текущая директория: " & objFSO.GetAbsolutePathName(".")

Dim objShell
Set objShell = CreateObject("WScript.Shell")
WScript.Echo "Платформа: Windows"

Dim objFolder
Set objFolder = objFSO.GetFolder(".")
Dim objFile
WScript.Echo "Файлы в текущей директории:"
For Each objFile In objFolder.Files
    WScript.Echo "- " & objFile.Name
Next

WScript.Echo "Выполнение плагина завершено."
WScript.Quit
```

#### Расширенный пример плагина на VBScript
```vbscript
' system-info.vbs
Option Explicit

Dim objFSO, objShell, objNetwork
Set objFSO = CreateObject("Scripting.FileSystemObject")
Set objShell = CreateObject("WScript.Shell")
Set objNetwork = CreateObject("WScript.Network")

WScript.Echo "Плагин системной информации Yunmonote"
WScript.Echo "======================================="

WScript.Echo "Имя компьютера: " & objNetwork.ComputerName
WScript.Echo "Имя пользователя: " & objNetwork.UserName
WScript.Echo "Операционная система: " & GetOSVersion()
WScript.Echo "Доступные диски:"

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
objOutputFile.WriteLine "Отчёт о системной информации"
objOutputFile.WriteLine "Создан: " & Now
objOutputFile.WriteLine "Имя компьютера: " & objNetwork.ComputerName
objOutputFile.WriteLine "Имя пользователя: " & objNetwork.UserName
objOutputFile.WriteLine "Операционная система: " & GetOSVersion()
objOutputFile.Close

WScript.Echo "Системная информация сохранена в: " & strOutputFile
WScript.Echo "Выполнение плагина завершено."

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
        GetOSVersion = "Неизвестно (Ошибка WMI)"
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
        FormatSize = lngSize & " байт"
    End If
End Function
```

### Установка и использование плагинов

1. **Разместите файл плагина**: Поместите файл (.js/.bat/.vbs) в директорию `plugins/`
2. **Загрузка в приложении**:
   - Откройте Yunmonote
   - Строка меню → "Плагины" → "Загрузить плагин"
   - Выберите файл плагина
3. **Выполнение**:
   - Строка меню → "Плагины" → "Выполнить плагин"
   - Выберите плагин в диалоговом окне
4. **Управление**:
   - Строка меню → "Плагины" → "Управление плагинами"
   - Просмотр, обновление и удаление установленных плагинов

### Примечания по безопасности плагинов

1. **Запускайте только доверенные плагины**: Плагины имеют доступ к файловой системе и сети
2. **Проверяйте исходный код**: Всегда проверяйте исходный код плагина перед выполнением
3. **Контроль разрешений**: Плагины имеют системные разрешения пользователя, запустившего их
4. **Ограничения изоляции**: Некоторые системы могут налагать дополнительные ограничения безопасности на выполнение скриптов

## Лицензия

Лицензия WTFPL, без дополнительных условий и положений.