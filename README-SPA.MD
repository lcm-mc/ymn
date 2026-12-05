# Yunmo Note - Un editor de texto implementado en Python

[中文(简体)](README.MD) | [中文(繁體)](README-CHI.MD) | [English](README-ENG.MD) | [Deutsch](README-GER.MD) | [français](README-FRA.MD) | [italiano](README-ITA.MD) | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | **español** | [Português](README-POR.MD) | [한국어](README-KOR.MD)

---

**Esta versión es una refactorización del Yunmo Note original**

## Dependencias:
#### Para usar la función de verificación de sintaxis se requiere una versión compatible con Java 21; para usar la función de complementos se requiere una versión compatible con Node.js v24.19.0; para instalar complementos que dependen de bibliotecas Python de terceros se requiere una versión compatible con Python 3.14.0.
#### Las versiones anteriores son versiones de dependencias verificadas; no se garantiza la estabilidad de otras versiones.

## Características

### 1. Compatibilidad con resaltado de sintaxis
Admite resaltado de sintaxis para los siguientes formatos de archivo:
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
- Corrección ortográfica para todos los idiomas compatibles con Language Tool (incluida la marca de errores ortográficos con subrayado ondulado rojo)


### 2. Verificación de sintaxis
Se proporciona verificación de sintaxis para los siguientes formatos, utilizando distintas bibliotecas, pero en su mayoría tree-sitter:
- JSON - verifica la validez sintáctica
- YAML - verifica la validez sintáctica
- XML - verifica la coincidencia de etiquetas
- HTML - verifica la coincidencia de etiquetas
- CSS - verifica la validez sintáctica
- INI - verifica el formato de secciones y pares clave-valor
- Markdown - verifica la sintaxis básica
- htm - reutiliza HTML
- py - verifica la sintaxis con ast.parse
- js - verifica con node --check (recurre a heurísticas de paréntesis cuando Node no está disponible)
- vbs
- bat
- qss

### 3. Sistema de complementos
- Admite complementos Node.js (.js/.mjs) (basados en el entorno Node.js)
- Los complementos Node.js pueden añadir controles GUI, manipular el editor y llamar a bibliotecas Python externas y extensiones Node.js
- Admite complementos de estilo .qss
- Proporciona gestión y ejecución de complementos

### 4. Interfaz de usuario
- Temas oscuro/predeterminado personalizables
- Función de buscar y reemplazar
- Configuración de fuentes
- Lista de archivos abiertos recientemente
- Barra de estado que muestra el formato del archivo y la posición del cursor

### 5. Gestión de la configuración
- Guarda y restaura el tamaño de la ventana
- Guarda y restaura la configuración de fuentes
- Guarda y restaura la selección de tema
- Gestiona los archivos abiertos recientemente

### 6. Compatibilidad con localización multilingüe de la interfaz

<details>
<summary>Haz clic para expandir / contraer la lista de idiomas (92 idiomas en total)</summary>

1. Chino simplificado (China continental)
2. Chino tradicional (Hong Kong, China)
3. Chino tradicional (Taiwán, China)
4. Chino clásico (Huaxia)
5. Inglés antiguo (inglés shakesperiano)
6. Inglés (Estados Unidos)
7. Inglés (Reino Unido, moderno)
8. Alemán (Alemania)
9. Alemán (Austria)
10. Ruso
11. Francés
12. Español
13. Japonés
14. Coreano
15. Finés
16. Polaco
17. Latín
18. Tibetano
19. Árabe
20. Manchu (transliteración)
21. Hmong (Hmong blanco)
22. Zhuang
23. Zulú
24. Checo (República Checa)
25. Sueco (Suecia)
26. Italiano (Italia)
27. Portugués (Brasil)
28. Portugués (Portugal)
29. Neerlandés (Países Bajos)
30. Turco (Turquía)
31. Vietnamita (Vietnam)
32. Hindi (India)
33. Bengalí (Bangladés)
34. Tailandés (Tailandia)
35. Indonesio (Indonesia)
36. Malayo (Malasia)
37. Hebreo (Israel)
38. Persa (Irán)
39. Urdu (Pakistán)
40. Tamil (India)
41. Telugu (India)
42. Lao (Laos)
43. Jemer (Camboya)
44. Birmano (Myanmar)
45. Sinhala (Sri Lanka)
46. Nepalí (Nepal)
47. Punjabi (India)
48. Guyaratí (India)
49. Canarés (India)
50. Malayalam (India)
51. Odia (India)
52. Asamés (India)
53. Bhojpuri (India)
54. Sindhi (India)
55. Ucraniano (Ucrania)
56. Rumano (Rumanía)
57. Húngaro (Hungría)
58. Griego (Grecia)
59. Búlgaro (Bulgaria)
60. Serbio (Serbia)
61. Croata (Croacia)
62. Eslovaco (Eslovaquia)
63. Esloveno (Eslovenia)
64. Lituano (Lituania)
65. Letón (Letonia)
66. Estonio (Estonia)
67. Islandés (Islandia)
68. Maltés (Malta)
69. Irlandés (Irlanda)
70. Galés (Reino Unido)
71. Gaélico escocés (Reino Unido)
72. Córnico (Reino Unido)
73. Bretón (Francia)
74. Occitano (Francia)
75. Corso (Francia)
76. Alemán suizo (Suiza)
77. Alemánico (Suiza)
78. Romanche (Suiza)
79. Frisón (Países Bajos)
80. Luxemburgués (Luxemburgo)
81. Feroés (Islas Feroe)
82. Groenlandés (Groenlandia)
83. Samoano (Samoa)
84. Tongano (Tonga)
85. Maorí (Nueva Zelanda)
86. Tuvaluano (Tuvalu)
87. Sami de Inari (Finlandia)
88. Sami meridional
89. Sami septentrional
90. Hawaiano (Estados Unidos)
91. Cherokee (Estados Unidos)
92. Chino Wu (Ningbo)

Nota: entre los archivos de traducción anteriores, los idiomas mayoritarios están en su mayoría traducidos por humanos, mientras que los idiomas minoritarios utilizan traducción por IA, con el modelo: deepseek v4-flash; los idiomas humorísticos/de broma como el dialecto de Ningbo están traducidos íntegramente por humanos.

</details>

### 7. Compatibilidad con verificación gramatical y ortográfica en lenguaje natural
#### Admite los siguientes idiomas


| Idioma | Dialectos/variantes compatibles |
| :--- | :--- |
| **Inglés (en)** | Australia (AU), Canadá (CA), Reino Unido (GB), Nueva Zelanda (NZ), Sudáfrica (ZA), Estados Unidos (US) |
| **Alemán (de)** | Austria (AT), Alemania (DE), Suiza (CH) |
| **Francés (fr)** | Bélgica (BE), Canadá (CA), Suiza (CH) |
| **Portugués (pt)** | Angola (AO), Brasil (BR), Mozambique (MZ), Portugal (PT) |
| **Español (es)** | Compatible con el uso de «voseo» |
| **Neerlandés (nl)** | Bélgica (BE) |
| **Catalán (ca)** | Balear (Balearic), Valenciano (Valencian) |

---

## Guía de desarrollo de complementos

### Escritura de complementos Node.js

Los complementos Node.js se escriben en JavaScript y se ejecutan en un subproceso `node` independiente. Los complementos se conectan al programa principal a través del objeto global `yunmo` y pueden:

- Crear y manipular **controles GUI** (añadidos al panel de complementos en el lado derecho de la ventana principal)
- Leer/escribir el **contenido del editor** actual, así como operaciones más detalladas de selección/cursor/línea
- Llamar a **bibliotecas Python externas** (numpy, openpyxl, requests, ...)
- Usar **extensiones Node.js** (`require` nativo: fs, path, http, módulos npm, ...)
- Acceder a **sesión/configuración**, **capacidades del sistema** (portapapeles, variables de entorno, ejecución de comandos, apertura de archivos y URL), **mejoras del sistema de archivos** y **diálogos de UI integrados** (los permisos correspondientes deben declararse en el encabezado del complemento)

#### Entorno de complementos

- Node.js debe estar instalado y añadido al PATH.
- Coloca los archivos de complemento en la carpeta `plugins/` del directorio actual, con extensión `.js` o `.mjs`.
- En tiempo de ejecución del complemento, `globalThis.yunmo` está listo.

#### Modelo de permisos (autorización declarativa)

Las capacidades básicas (lectura/escritura del editor, gestión de controles, `pyImport`, etc.) están abiertas a todos los complementos de forma predeterminada. Las **capacidades de alto privilegio** (lectura/escritura de configuración, portapapeles, variables de entorno, ejecución de comandos, mejoras del sistema de archivos, apertura de archivos/URL, diálogos de UI integrados) requieren que declares `@permission <nombre>` en el encabezado del archivo del complemento antes de que el proceso principal las permita; los permisos no declarados serán denegados y devolverán un error `missing permission`.

```javascript
/**
 * Ejemplo de declaración de permisos: simplemente comenta los permisos que uses al principio del archivo
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| Nombre del permiso | API permitidas |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})` (ejecutar comandos externos) |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> Puedes encontrar un ejemplo completo que cubre todas las nuevas API y declaraciones de permisos en `src/plugins/example_advanced.js`.

#### Ejemplo: complemento Node.js básico

```javascript
// hello-world.js
// Usar módulos integrados de Node.js (extensiones Node.js)
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // Leer el contenido del editor
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### Ejemplo: añadir controles GUI

Los complementos Node.js pueden añadir controles al panel de complementos en el lado derecho de la ventana principal. Los eventos de clic de los controles se envían al complemento con la forma `click_<handle>`.

```javascript
// gui-demo.js
async function main() {
  // Crear una etiqueta y un botón, obteniendo los handles de los controles
  const status = await yunmo.createWidget('QLabel', { text: 'Selecciona un archivo' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Introduce contenido…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Contar palabras' });

  // Colocar los controles en el panel de complementos
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // Escuchar los eventos de clic del botón (click_<handle>)
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `Introducidas ${words} palabras, ${text.length} caracteres`);
  });
}
main();
```

> Nota: `createWidget` devuelve un handle de control; `click_<handle>` corresponde al nombre del evento de clic del control.

Tipos de controles compatibles: `QLabel`, `QPushButton`, `QLineEdit`, `QPlainTextEdit`, `QTextEdit`, `QCheckBox`, `QComboBox`, `QSpinBox`, `QListWidget`.

#### Ejemplo: llamar a bibliotecas Python externas

```javascript
// python-demo.js
async function main() {
  // Importar una biblioteca Python externa (debe estar instalada)
  const np = await yunmo.pyImport('numpy');

  // Llamadas a métodos: await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // Acceso a atributos: await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` devuelve un **proxy encadenado perezoso**: `await obj.attr` obtiene un atributo, `await obj.method(args)` llama a un método; cuando necesites pasar un objeto proxy como argumento a otra llamada Python, simplemente pasa el proxy directamente. Cuando un objeto ya no sea necesario, puedes liberar el handle con `yunmo.pyRelease(obj._handle)`.

#### Ejemplo: nuevas API y declaraciones de permisos

Las API de alto privilegio requieren que los permisos se declaren al principio del archivo; el siguiente ejemplo muestra el uso de nuevas capacidades como mejoras del editor, configuración, portapapeles y sistema de archivos (consulta `src/plugins/example_advanced.js` para ver un ejemplo completo):

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // Mejoras del editor (no se requiere permiso)
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('Texto reemplazado');

  // Sesión / configuración (@permission config)
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // Portapapeles (@permission clipboard)
  await yunmo.clipboardWrite('Desde el complemento');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // Sistema de archivos (@permission filesystem)
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('Entradas del directorio del complemento: ' + entries.length);

  // Ejecutar comandos externos / variables de entorno (requiere @permission exec / env respectivamente)
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### Descripción general de la API de yunmo

**Básicas (no se requiere permiso)**

| Método | Descripción |
| --- | --- |
| `log(...args)` | Mostrar registros |
| `getEditorText()` / `setEditorText(text)` | Leer/escribir el contenido del editor |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Operaciones de selección |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Obtener/posicionar el cursor (block empieza en 0) |
| `getBlockCount()` | Número total de líneas (bloques) del documento |
| `getLineText(line)` | Leer el contenido de una línea especificada |
| `getEditorPath()` | Ruta del archivo actual |
| `getCharacterCount()` | Número total de caracteres del documento |
| `getSelection()` / `setSelection(start, end)` | Leer/establecer la selección ({start, end, text}) |
| `insertTextAt(position, text)` | Insertar texto en una posición especificada del documento |
| `getDocumentModified()` / `setDocumentModified(bool)` | Leer/establecer el indicador de «no guardado» del documento |
| `createWidget(type, props)` | Crear un control, devuelve un handle (props admite text / placeholder / checked) |
| `setText(handle, text)` / `getText(handle)` | Leer/establecer el texto del control |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | Establecer/leer propiedades del control (enabled / visible / tooltip, etc.) |
| `setWidgetItems(handle, items)` | Establecer elementos para QComboBox / QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Leer/establecer el índice seleccionado actual |
| `getCurrentItemText(handle)` | Leer el texto del elemento seleccionado actual |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | Leer/establecer el estado de marcado de QCheckBox |
| `addToLayout(handle, index?)` | Colocar un control en el panel de complementos |
| `clearPluginPanel()` | Vaciar los controles del panel de complementos |
| `on(name, handler)` / `off(name, handler?)` | Escuchar/eliminar eventos del proceso principal (como clic de control `click_<handle>`, conmutación `switch_<handle>`, cambio de texto `change_<handle>`, casilla de verificación `toggled_<handle>`) |
| `showMessage(level, title, text)` | Mostrar un cuadro de mensaje (level: info / warning / question / critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Leer/establecer el título de la ventana principal |
| `getSystemInfo()` | Obtener información del entorno del sistema / Python / Node |
| `getPluginInfo()` | Obtener la ruta, el nombre y otros metadatos del complemento actual |
| `getLanguage()` | Obtener el código de idioma de la interfaz actual |
| `getCurrentFileFormat()` | Formato del documento actual (json / md / html ...) |
| `getAppTitle()` | Título de la ventana principal |
| `readFile(path)` / `writeFile(path, content)` | Leer/escribir archivos a través del proceso principal (multiplataforma) |
| `pyImport(moduleName)` | Importar una biblioteca Python externa, devuelve un objeto proxy |
| `pyCall(handle, args)` | Llamar a un objeto Python importado, devuelve un valor sin procesar o un proxy de objeto |
| `pyExecute(code)` | Ejecutar código Python arbitrario, devuelve `repr` |
| `pyRelease(handle)` | Liberar un handle de objeto Python no utilizado (recuperar memoria) |
| `finish(result)` | Finalizar el complemento y devolver un resultado |

**Requiere permisos declarados (consulta el modelo de permisos anterior)**

| Método | Permiso requerido | Descripción |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | Leer/escribir la configuración de la aplicación (devuelve todo si se omite key) |
| `getRecentFiles()` | `config` | Lista de archivos abiertos recientemente |
| `clipboardRead()` | `clipboard` | Leer el portapapeles del sistema |
| `clipboardWrite(text)` | `clipboard` | Escribir en el portapapeles del sistema |
| `getEnv(name?)` | `env` | Leer variables de entorno (devuelve todo si se omite name) |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | Ejecutar un comando externo, devuelve `{code, stdout, stderr}` |
| `listDir(path)` | `filesystem` | Listar un directorio, devuelve una matriz de entradas (con is_dir / size) |
| `pathExists(path)` | `filesystem` | Comprobar si existe una ruta |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | Lectura/escritura binaria (base64) |
| `appendFile(path, content)` | `filesystem` | Añadir texto |
| `moveFile(src, dst)` | `filesystem` | Mover/renombrar |
| `removeFile(path)` | `filesystem` | Eliminar un archivo o directorio |
| `openUrl(url)` | `open` | Abrir una URL con el navegador predeterminado del sistema |
| `openFile({path, app?})` | `open` | Abrir un archivo con el programa predeterminado del sistema (o una app especificada) |
| `openFileDialog({title?, dir?, filter?})` | `ui` | Cuadro de diálogo de apertura de archivo, devuelve la ruta (cadena vacía si se cancela) |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | Cuadro de diálogo de guardado de archivo, devuelve la ruta |
| `inputDialog({title?, label?, default?})` | `ui` | Cuadro de diálogo de entrada, devuelve `{ok, text}` |
| `showStatusMessage(text, timeout?)` | `ui` | Mostrar un mensaje temporal en la barra de estado inferior |
| `showAlert({level, title, text})` | `ui` | Mostrar un cuadro de mensaje (level: info / warning / critical / question) |

> Cuando un permiso no está declarado, los métodos protegidos anteriores rechazarán la Promise, y el mensaje de error contendrá `missing permission`.

#### Instalación y uso de complementos

1. **Colocar archivos de complemento**: coloca los archivos de complemento (.js/.mjs) en la carpeta `plugins/` del directorio actual
2. **Cargar en la aplicación**:
   - Abre Yunmo Note
   - Selecciona «Complemento» → «Cargar complemento» en la barra de menús
   - Selecciona tu archivo de complemento
3. **Ejecutar el complemento**:
   - Selecciona «Complemento» → «Ejecutar complemento» en la barra de menús
   - Selecciona el complemento a ejecutar en el cuadro de diálogo que aparece
4. **Gestionar complementos**:
   - Selecciona «Complemento» → «Gestión de complementos» en la barra de menús
   - Puedes ver, actualizar y eliminar los complementos instalados

> Yunmo Note ha dejado de admitir complementos por lotes `.bat` y complementos VBScript `.vbs`, y solo conserva los complementos Node.js (.js/.mjs) y los complementos de estilo .qss.

#### Notas de seguridad de los complementos

1. **Ejecuta solo complementos de confianza**: los complementos pueden acceder a tu sistema de archivos y a la red
2. **Inspecciona el código fuente**: asegúrate de inspeccionar el código fuente del complemento antes de ejecutarlo
3. **Control de permisos**: los complementos solo obtienen las capacidades de alto privilegio correspondientes (`config` / `exec` / `filesystem` / `clipboard`, etc.) después de declararlas en el encabezado del archivo; las capacidades básicas están abiertas de forma predeterminada. Antes de instalar complementos de fuentes desconocidas, confirma que sus declaraciones `@permission` coinciden con tus expectativas. A pesar de la autorización declarativa, los complementos siguen ejecutándose con los privilegios del sistema del usuario que ejecuta el programa. ¡No ejecutes complementos de procedencia desconocida!!!
4. **Limitaciones de la sandbox**: algunos sistemas pueden imponer restricciones de seguridad adicionales a la ejecución de scripts

---

## Agradecimientos

- Gracias a [Alibaba Iconfont](https://www.iconfont.cn) por proporcionar recursos de iconos gratuitos
- Gracias a [Lanzou Cloud](https://lanzou.com) por proporcionar servicios gratuitos de almacenamiento de archivos
- Gracias a todos los patrocinadores
- Gracias a todos los probadores y usuarios que aportaron comentarios
##### Lista de agradecimiento a patrocinadores
###### Ninguno por el momento

---

## Donar
 Si crees que Yunmo Note te resulta útil, puedes [donar](https://afdian.com/a/hotsmp) para apoyar el desarrollo.
 Además, si tienes sugerencias o comentarios, también puedes contactarme a través del [correo electrónico personal del autor](mailto:liuchimo@outlook.com)

---

## Licencia
###### Apache License 2.0

---

## Declaración legal y términos y condiciones (T&C)
#### Debes leer esta sección antes de utilizar el software binario de este proyecto o distribuir el código fuente del proyecto.

1. Este proyecto está licenciado bajo la Apache License 2.0. Deberías haber recibido una copia de la Apache License 2.0 con este proyecto; si no, consulta [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)
2. Cuando utilices, copies, modifiques o distribuyas este proyecto de cualquier forma (incluido el código fuente y el código objeto), deberás cumplir los términos de la Apache License 2.0.
3. Cualquier disputa derivada de o relacionada con este proyecto se resolverá mediante negociación amistosa entre las partes; si no se llega a un acuerdo en el plazo de treinta días a partir de la fecha en que una parte notifique por escrito a la otra, cualquiera de las partes podrá interponer una demanda ante el tribunal popular competente del lugar de residencia habitual del actual mantenedor principal de este proyecto.
4. La celebración, validez, interpretación, ejecución y resolución de disputas del presente documento se regirán por la legislación de la región continental de la República Popular China (excluida la legislación de Hong Kong, Macao y Taiwán).


###### Copyright © LCM_MC 2026. Todos los derechos no concedidos expresamente están reservados.
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
