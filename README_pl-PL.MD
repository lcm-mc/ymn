# Yunmonote – Edytor tekstu dla PyQt6

***Czy to naprawdę tylko edytor tekstu?***

### Od wersji 16.3-B1 projekt jest udostępniany na licencji WTFPL.

## Historia zmian
- 2026/08/12
Przeprowadzono optymalizację wydajności; usunięto funkcje z poważnymi problemami, które zostaną dodane w przyszłości.

- 2026/03/15 Dodano obsługę wielu języków, jak szczegółowo opisano poniżej. Naprawiono również problem z aktualizacją podświetlania w czasie rzeczywistym, dodano podzielony ekran do edycji + podgląd na żywo, przełączono na Python 3.14 w celu poprawy wydajności oraz dodano domyślne dostosowywanie do motywu systemowego.
1. Chiński uproszczony (Chiny kontynentalne)
2. Chiński tradycyjny (Hongkong)
3. Chiński tradycyjny (Tajwan)
4. Klasyczny chiński (Huaxia)
5. Angielski (Stany Zjednoczone)
6. Angielski (Wielka Brytania)
7. Niemiecki (Niemcy)
8. Niemiecki (Austria)
9. Rosyjski
10. Francuski
11. Hiszpański
12. Japoński
13. Koreański
14. Fiński
15. Polski

## Funkcje

### 1. Podświetlanie składni
Obsługiwane formaty plików:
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
- Kolejne formaty zostaną dodane w przyszłości. Języki programowania nie są planowane w najbliższym czasie.

### 2. Sprawdzanie składni
Sprawdzanie składni dla:
- JSON – Walidacja składni
- YAML – Walidacja składni
- XML – Dopasowanie tagów
- HTML – Dopasowanie tagów
- CSS – Walidacja składni
- INI – Format sekcji i par klucz-wartość
- Markdown – Podstawowa składnia
- htm – Wykorzystuje sprawdzanie HTML
- py – Podstawowy poziom
- qss – Wykorzystuje sprawdzanie CSS

### 3. System wtyczek
- Wtyczki w JavaScript (.js)
- Wtyczki w Batch (.bat)
- Wtyczki w VBScript (.vbs)
- Zarządzanie i wykonywanie wtyczek

### 4. Interfejs użytkownika
- Niestandardowy motyw ciemny/domyślny
- Wyszukiwanie i zastępowanie
- Ustawienia czcionki
- Lista ostatnio otwieranych plików
- Pasek stanu z informacją o formacie pliku i pozycji kursora

### 5. Zarządzanie konfiguracją
- Zapisywanie i przywracanie rozmiaru okna
- Zapisywanie i przywracanie ustawień czcionki
- Zapisywanie i przywracanie wybranego motywu
- Zarządzanie ostatnio otwieranymi plikami

## Instalacja zależności

```bash
pip install -r requirements.txt
```

## Użytkowanie

### Windows:
1. Pobierz pakiet instalacyjny (wersja testowa to skompresowany plik wykonywalny)
[[Pobierz](https://github.com/LCMLCMLCMLCM/yunmo_note_/releases/latest)]

2. Rozpakuj / Uruchom instalator

3. Uruchomienie:
Kliknij dwukrotnie skrót / Uruchom yunmonote.exe

### Linux:
Nie udostępniamy pakietu instalacyjnego dla Linuksa.

1. Sklonuj repozytorium
```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/ 
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
cd src
python3 main.py
```

### Mac
Nie udostępniamy pakietu instalacyjnego dla Maca.

```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
python3 src/main.py
```

## Przewodnik tworzenia wtyczek

### Tworzenie wtyczek w JavaScript

Wtyczki JavaScript mogą być uruchamiane w środowisku Node.js z dostępem do zasobów systemowych i sieci.

#### Przykładowa wtyczka w JavaScript
```javascript
// hello-world.js
console.log("Witaj z wtyczki Yunmonote!");
console.log("Bieżący katalog roboczy:", process.cwd());

// Pobranie argumentów wiersza poleceń (jeśli istnieją)
const args = process.argv.slice(2);
if (args.length > 0) {
    console.log("Przekazane argumenty:", args);
}

// Dostęp do informacji systemowych
const os = require('os');
console.log("Platforma:", os.platform());
console.log("Architektura:", os.arch());

// Operacje na plikach
const fs = require('fs');

fs.readdir('.', (err, files) => {
    if (err) {
        console.error("Błąd odczytu katalogu:", err);
    } else {
        console.log("Pliki w bieżącym katalogu:");
        files.forEach(file => {
            console.log("- " + file);
        });
    }
});
```

#### Zaawansowany przykład wtyczki w JavaScript
```javascript
// file-processor.js
const fs = require('fs');
const path = require('path');

function processTextFile(inputPath, outputPath) {
    if (!fs.existsSync(inputPath)) {
        console.error(`Plik wejściowy nie istnieje: ${inputPath}`);
        return;
    }

    const content = fs.readFileSync(inputPath, 'utf8');
    const processedContent = content.toUpperCase();
    fs.writeFileSync(outputPath, processedContent, 'utf8');
    console.log(`Przetworzony plik zapisany jako: ${outputPath}`);
}

if (process.argv.length > 3) {
    const inputFile = process.argv[2];
    const outputFile = process.argv[3];
    processTextFile(inputFile, outputFile);
} else {
    console.log("Użycie: node file-processor.js <plik-wejściowy> <plik-wyjściowy>");
}
```

### Tworzenie wtyczek w Batch (Windows)

#### Przykładowa wtyczka w Batch
```batch
@echo off
echo Witaj z wtyczki Batch Yunmonote!
echo Bieżący katalog: %CD%
echo Platforma: Windows
echo Data: %DATE%
echo Czas: %TIME%
dir /b
pause
```

#### Zaawansowany przykład wtyczki w Batch
```batch
@echo off
setlocal enabledelayedexpansion
echo Wtyczka tworzenia kopii zapasowej Yunmonote
echo ============================================

if "%~1"=="" (
    echo Użycie: file-backup.bat ^<katalog-źródłowy^>
    pause
    exit /b 1
)

set "SOURCE_DIR=%~1"
set "BACKUP_DIR=%SOURCE_DIR%\backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
set "BACKUP_DIR=%BACKUP_DIR: =0%"

echo Katalog źródłowy: %SOURCE_DIR%
echo Katalog kopii zapasowej: %BACKUP_DIR%

if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

for /f "delims=" %%i in ('dir /s /b "%SOURCE_DIR%" ^| findstr /v /i "\\backup_"') do (
    if exist "%%i" (
        set "REL_PATH=%%~pri"
        set "REL_PATH=!REL_PATH:%SOURCE_DIR%=!"
        set "TARGET_DIR=%BACKUP_DIR%!REL_PATH!"
        if not exist "!TARGET_DIR!" mkdir "!TARGET_DIR!"
        copy "%%i" "!TARGET_DIR!" >nul
        echo Skopiowano: %%~nxi
    )
)

echo Kopia zapasowa zakończona!
pause
```

### Tworzenie wtyczek w VBScript (Windows)

#### Przykładowa wtyczka w VBScript
```vbscript
' hello-world.vbs
WScript.Echo "Witaj z wtyczki VBScript Yunmonote!"

Dim objFSO
Set objFSO = CreateObject("Scripting.FileSystemObject")
WScript.Echo "Bieżący katalog: " & objFSO.GetAbsolutePathName(".")

Dim objShell
Set objShell = CreateObject("WScript.Shell")
WScript.Echo "Platforma: Windows"

Dim objFolder
Set objFolder = objFSO.GetFolder(".")
Dim objFile
WScript.Echo "Pliki w bieżącym katalogu:"
For Each objFile In objFolder.Files
    WScript.Echo "- " & objFile.Name
Next

WScript.Echo "Wykonanie wtyczki zakończone."
WScript.Quit
```

#### Zaawansowany przykład wtyczki w VBScript
```vbscript
' system-info.vbs
Option Explicit

Dim objFSO, objShell, objNetwork
Set objFSO = CreateObject("Scripting.FileSystemObject")
Set objShell = CreateObject("WScript.Shell")
Set objNetwork = CreateObject("WScript.Network")

WScript.Echo "Wtyczka informacji systemowych Yunmonote"
WScript.Echo "=========================================="

WScript.Echo "Nazwa komputera: " & objNetwork.ComputerName
WScript.Echo "Nazwa użytkownika: " & objNetwork.UserName
WScript.Echo "System operacyjny: " & GetOSVersion()
WScript.Echo "Dostępne dyski:"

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
objOutputFile.WriteLine "Raport informacji systemowych"
objOutputFile.WriteLine "Wygenerowano: " & Now
objOutputFile.WriteLine "Nazwa komputera: " & objNetwork.ComputerName
objOutputFile.WriteLine "Nazwa użytkownika: " & objNetwork.UserName
objOutputFile.WriteLine "System operacyjny: " & GetOSVersion()
objOutputFile.Close

WScript.Echo "Informacje systemowe zapisane w: " & strOutputFile
WScript.Echo "Wykonanie wtyczki zakończone."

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
        GetOSVersion = "Nieznany (Błąd WMI)"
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
        FormatSize = lngSize & " bajtów"
    End If
End Function
```

### Instalacja i użytkowanie wtyczek

1. **Umieść plik wtyczki**: Włóż plik (.js/.bat/.vbs) do katalogu `plugins/`
2. **Załaduj w aplikacji**:
   - Otwórz Yunmonote
   - Pasek menu → "Wtyczki" → "Załaduj wtyczkę"
   - Wybierz plik wtyczki
3. **Wykonaj**:
   - Pasek menu → "Wtyczki" → "Wykonaj wtyczkę"
   - Wybierz wtyczkę z okna dialogowego
4. **Zarządzanie**:
   - Pasek menu → "Wtyczki" → "Zarządzanie wtyczkami"
   - Przeglądaj, odświeżaj i usuwaj zainstalowane wtyczki

### Uwagi dotyczące bezpieczeństwa wtyczek

1. **Uruchamiaj tylko zaufane wtyczki**: Wtyczki mają dostęp do systemu plików i sieci
2. **Sprawdzaj kod źródłowy**: Zawsze sprawdzaj kod źródłowy wtyczki przed uruchomieniem
3. **Kontrola uprawnień**: Wtyczki mają uprawnienia systemowe użytkownika, który je uruchamia
4. **Ograniczenia piaskownicy**: Niektóre systemy mogą nakładać dodatkowe ograniczenia bezpieczeństwa na wykonywanie skryptów

## Licencja

Licencja WTFPL, bez dodatkowych warunków i postanowień.