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
- Complementos en Node.js (.js/.mjs): se ejecutan en un subproceso de Node.js y pueden añadir widgets GUI, leer/escribir el contenido del editor, llamar a bibliotecas Python externas (a través de pyImport) y usar extensiones de Node.js (require)
- Complementos de estilo .qss (Qt Style Sheets)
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

Yunmo Note admite complementos en Node.js (.js/.mjs). Se ejecutan en un subproceso de Node.js y usan el objeto global `yunmo` para: crear y controlar widgets GUI (que se añaden al panel de complementos del lado derecho de la ventana principal), leer/escribir el contenido del editor, llamar a bibliotecas Python externas (numpy, openpyxl, requests, etc.) y usar extensiones de Node.js (require nativo: fs, path, http, módulos npm).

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

### Widgets GUI en Node.js

Los complementos en Node.js pueden añadir widgets Qt (QLabel, QPushButton, QLineEdit, QPlainTextEdit, QTextEdit, QCheckBox, QComboBox, QSpinBox, QListWidget) al panel de complementos del lado derecho de la ventana principal. El nombre del evento de clic es `click_<handle>`.

#### Ejemplo de widget GUI
```javascript
// gui-demo.js
async function main() {
  const status = await yunmo.createWidget('QLabel', { text: '' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Introduce texto…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Contar' });
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    await yunmo.setText(status, 'Caracteres: ' + text.length);
  });
}
main();
```

### Llamada a bibliotecas Python externas

Los complementos pueden llamar a bibliotecas Python externas (numpy, openpyxl, requests, etc.) mediante `yunmo.pyImport(module)`, que importa el módulo y devuelve un objeto proxy con el que se pueden invocar sus funciones y atributos.

#### Ejemplo de llamada a una biblioteca Python
```javascript
// python-demo.js
async function main() {
  const np = await yunmo.pyImport('numpy');
  const arr = np['array']([1, 2, 3, 4, 5]);
  const mean = await arr['mean']();
  yunmo.log('numpy mean = ' + mean);
}
```

### API de yunmo

| Función | Descripción |
| --- | --- |
| `log(...args)` | Emitir log |
| `getEditorText()` / `setEditorText(text)` | Leer/escribir contenido del editor |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Operaciones de selección |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Obtener/establecer la posición del cursor (el bloque comienza en 0) |
| `getBlockCount()` | Número total de líneas (bloques) en el documento |
| `getLineText(line)` | Leer el contenido de una línea determinada |
| `getEditorPath()` | Ruta del archivo actual |
| `createWidget(type, props)` | Crear un widget, devuelve un manejador (props: text/placeholder/checked) |
| `setText(handle, text)` / `getText(handle)` | Establecer/obtener texto del widget |
| `setWidgetProperty(handle, prop, value)` | Establecer propiedad del widget (enabled/visible/tooltip, etc.) |
| `getWidgetProperty(handle, prop)` | Leer una propiedad del widget (enabled/visible/tooltip, etc.) |
| `setWidgetItems(handle, items)` | Establecer elementos de un QComboBox/QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Obtener/establecer el índice de selección actual |
| `getCurrentItemText(handle)` | Obtener el texto del elemento actualmente seleccionado |
| `addToLayout(handle, index?)` | Colocar widget en el panel de plugins |
| `clearPluginPanel()` | Vaciar todos los widgets del panel de complementos |
| `on(name, handler)` | Escuchar eventos del host (p. ej. clic `click_<handle>`) |
| `showMessage(level, title, text)` | Mostrar un cuadro de mensaje (level: info/warning/question/critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Obtener/establecer el título de la ventana principal |
| `readFile(path)` / `writeFile(path, content)` | Leer/escribir archivos mediante el proceso host (multiplataforma) |
| `pyImport(moduleName)` | Importar biblioteca Python externa, devuelve un objeto proxy |
| `pyCall(handle, args)` | Llamar a un objeto Python importado |
| `pyExecute(code)` | Ejecutar código Python arbitrario, devuelve repr |
| `finish(result)` | Terminar el plugin y devolver un resultado |

> **Nota:** Yunmo Note ya no admite complementos por lotes .bat ni complementos VBScript .vbs; solo se admiten complementos Node.js (.js/.mjs) y complementos de estilo .qss.

### Instalación y uso de complementos

1. **Colocar el archivo del complemento**: Poner el archivo (.js/.mjs) en el directorio `plugins/`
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