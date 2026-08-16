# Yunmonote – Editor de texto para PyQt6

***¿Realmente es solo un editor de texto?***

### A partir de la versión 16.3-B1, este proyecto se publica bajo la licencia WTFPL.

## Registro de cambios
- 2026/08/12
Se realizaron optimizaciones de rendimiento; se eliminaron funciones con problemas graves que se añadirán más adelante.

- 2026/03/15 Se añadió soporte multilingüe, como se detalla a continuación. También se corrigió el problema de que el resaltado no se actualizaba en tiempo real, se añadió edición dividida en tiempo real + vista previa, se cambió a Python 3.14 para mejorar el rendimiento y se añadió la opción de seguir el tema del sistema por defecto.
1. Chino simplificado (China continental)
2. Chino tradicional (Hong Kong)
3. Chino tradicional (Taiwán)
4. Chino clásico (Huaxia)
5. Inglés (Estados Unidos)
6. Inglés (Reino Unido)
7. Alemán (Alemania)
8. Alemán (Austria)
9. Ruso
10. Francés
11. Español
12. Japonés
13. Coreano
14. Finés
15. Polaco

## Características

### 1. Resaltado de sintaxis
Formatos de archivo compatibles:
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
- Se añadirán más formatos en el futuro. Los lenguajes de programación no están previstos a corto plazo.

### 2. Verificación de sintaxis
Se proporciona verificación de sintaxis para:
- JSON – Validar sintaxis
- YAML – Validar sintaxis
- XML – Coincidencia de etiquetas
- HTML – Coincidencia de etiquetas
- CSS – Validar sintaxis
- INI – Formato de secciones y clave-valor
- Markdown – Sintaxis básica
- htm – Reutiliza el verificador de HTML
- py – Nivel básico
- qss – Reutiliza el verificador de CSS

### 3. Sistema de complementos (plugins)
- Complementos en JavaScript (.js)
- Complementos en Batch (.bat)
- Complementos en VBScript (.vbs)
- Gestión y ejecución de complementos

### 4. Interfaz de usuario
- Tema oscuro/predeterminado personalizable
- Buscar y reemplazar
- Configuración de fuente
- Lista de archivos abiertos recientemente
- Barra de estado que muestra el formato del archivo y la posición del cursor

### 5. Gestión de configuración
- Guardar y restaurar el tamaño de la ventana
- Guardar y restaurar la configuración de fuente
- Guardar y restaurar la selección de tema
- Gestionar archivos abiertos recientemente

## Instalar dependencias

```bash
pip install -r requirements.txt
```

## Uso

### Windows:
1. Descargar el paquete de instalación (la versión de prueba es un archivo ejecutable comprimido)
[[Descargar](https://github.com/LCMLCMLCMLCM/yunmo_note_/releases/latest)]

2. Extraer/Ejecutar el instalador

3. Iniciar:
Hacer doble clic en el acceso directo / Ejecutar yunmonote.exe

### Linux:
No proporcionamos un paquete de instalación para Linux.

1. Clonar el repositorio
```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/ 
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
cd src
python3 main.py
```

### Mac
No proporcionamos un paquete de instalación para Mac.

```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/
cd yunmo_note_
python -m venv venv
pip install -r requirements.txt
python3 src/main.py
```

## Guía de desarrollo de complementos

### Desarrollo de complementos en JavaScript

Los complementos en JavaScript pueden ejecutarse en un entorno Node.js, con acceso a recursos del sistema y la red.

#### Ejemplo de complemento en JavaScript
```javascript
// hello-world.js
console.log("¡Hola desde el complemento de Yunmonote!");
console.log("Directorio de trabajo actual:", process.cwd());

// Obtener argumentos de línea de comandos (si los hay)
const args = process.argv.slice(2);
if (args.length > 0) {
    console.log("Argumentos pasados:", args);
}

// Acceder a información del sistema
const os = require('os');
console.log("Plataforma:", os.platform());
console.log("Arquitectura:", os.arch());

// Operaciones con archivos
const fs = require('fs');

fs.readdir('.', (err, files) => {
    if (err) {
        console.error("Error al leer el directorio:", err);
    } else {
        console.log("Archivos en el directorio actual:");
        files.forEach(file => {
            console.log("- " + file);
        });
    }
});
```

#### Ejemplo avanzado de complemento en JavaScript
```javascript
// file-processor.js
const fs = require('fs');
const path = require('path');

function processTextFile(inputPath, outputPath) {
    if (!fs.existsSync(inputPath)) {
        console.error(`El archivo de entrada no existe: ${inputPath}`);
        return;
    }

    const content = fs.readFileSync(inputPath, 'utf8');
    const processedContent = content.toUpperCase();
    fs.writeFileSync(outputPath, processedContent, 'utf8');
    console.log(`Archivo procesado guardado en: ${outputPath}`);
}

if (process.argv.length > 3) {
    const inputFile = process.argv[2];
    const outputFile = process.argv[3];
    processTextFile(inputFile, outputFile);
} else {
    console.log("Uso: node file-processor.js <archivo-entrada> <archivo-salida>");
}
```

### Desarrollo de complementos en Batch (Windows)

#### Ejemplo de complemento en Batch
```batch
@echo off
echo ¡Hola desde el complemento Batch de Yunmonote!
echo Directorio actual: %CD%
echo Plataforma: Windows
echo Fecha: %DATE%
echo Hora: %TIME%
dir /b
pause
```

#### Ejemplo avanzado de complemento en Batch
```batch
@echo off
setlocal enabledelayedexpansion
echo Complemento de copia de seguridad de Yunmonote
echo =============================================

if "%~1"=="" (
    echo Uso: file-backup.bat ^<directorio-origen^>
    pause
    exit /b 1
)

set "SOURCE_DIR=%~1"
set "BACKUP_DIR=%SOURCE_DIR%\backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
set "BACKUP_DIR=%BACKUP_DIR: =0%"

echo Directorio origen: %SOURCE_DIR%
echo Directorio de copia de seguridad: %BACKUP_DIR%

if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

for /f "delims=" %%i in ('dir /s /b "%SOURCE_DIR%" ^| findstr /v /i "\\backup_"') do (
    if exist "%%i" (
        set "REL_PATH=%%~pri"
        set "REL_PATH=!REL_PATH:%SOURCE_DIR%=!"
        set "TARGET_DIR=%BACKUP_DIR%!REL_PATH!"
        if not exist "!TARGET_DIR!" mkdir "!TARGET_DIR!"
        copy "%%i" "!TARGET_DIR!" >nul
        echo Copiado: %%~nxi
    )
)

echo ¡Copia de seguridad completada!
pause
```

### Desarrollo de complementos en VBScript (Windows)

#### Ejemplo de complemento en VBScript
```vbscript
' hello-world.vbs
WScript.Echo "¡Hola desde el complemento VBScript de Yunmonote!"

Dim objFSO
Set objFSO = CreateObject("Scripting.FileSystemObject")
WScript.Echo "Directorio actual: " & objFSO.GetAbsolutePathName(".")

Dim objShell
Set objShell = CreateObject("WScript.Shell")
WScript.Echo "Plataforma: Windows"

Dim objFolder
Set objFolder = objFSO.GetFolder(".")
Dim objFile
WScript.Echo "Archivos en el directorio actual:"
For Each objFile In objFolder.Files
    WScript.Echo "- " & objFile.Name
Next

WScript.Echo "Ejecución del complemento completada."
WScript.Quit
```

#### Ejemplo avanzado de complemento en VBScript
```vbscript
' system-info.vbs
Option Explicit

Dim objFSO, objShell, objNetwork
Set objFSO = CreateObject("Scripting.FileSystemObject")
Set objShell = CreateObject("WScript.Shell")
Set objNetwork = CreateObject("WScript.Network")

WScript.Echo "Complemento de información del sistema de Yunmonote"
WScript.Echo "==================================================="

WScript.Echo "Nombre del equipo: " & objNetwork.ComputerName
WScript.Echo "Nombre de usuario: " & objNetwork.UserName
WScript.Echo "Sistema operativo: " & GetOSVersion()
WScript.Echo "Unidades disponibles:"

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
objOutputFile.WriteLine "Informe de información del sistema"
objOutputFile.WriteLine "Generado el: " & Now
objOutputFile.WriteLine "Nombre del equipo: " & objNetwork.ComputerName
objOutputFile.WriteLine "Nombre de usuario: " & objNetwork.UserName
objOutputFile.WriteLine "Sistema operativo: " & GetOSVersion()
objOutputFile.Close

WScript.Echo "Información del sistema guardada en: " & strOutputFile
WScript.Echo "Ejecución del complemento completada."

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
        GetOSVersion = "Desconocido (Error WMI)"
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

### Instalación y uso de complementos

1. **Colocar el archivo del complemento**: Poner el archivo (.js/.bat/.vbs) en el directorio `plugins/`
2. **Cargar en la aplicación**:
   - Abrir Yunmonote
   - Barra de menú → "Complementos" → "Cargar complemento"
   - Seleccionar el archivo del complemento
3. **Ejecutar**:
   - Barra de menú → "Complementos" → "Ejecutar complemento"
   - Seleccionar el complemento en el diálogo
4. **Gestión**:
   - Barra de menú → "Complementos" → "Gestión de complementos"
   - Ver, actualizar y eliminar complementos instalados

### Notas de seguridad sobre complementos

1. **Ejecutar solo complementos de confianza**: Los complementos pueden acceder al sistema de archivos y la red
2. **Revisar el código fuente**: Siempre revisar el código fuente del complemento antes de ejecutarlo
3. **Control de permisos**: Los complementos tienen los permisos del sistema del usuario que los ejecuta
4. **Restricciones de sandbox**: Algunos sistemas pueden imponer restricciones de seguridad adicionales a la ejecución de scripts

## Licencia

Licencia WTFPL, sin términos ni condiciones adicionales.