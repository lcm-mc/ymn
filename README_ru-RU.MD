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
- Плагины на Node.js (.js/.mjs) — добавление виджетов GUI, чтение/запись содержимого редактора, вызов внешних библиотек Python и расширений Node.js
- Плагины стилей на QSS (.qss)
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

Yunmo Note поддерживает плагины Node.js (.js/.mjs). Они выполняются в дочернем процессе node и используют глобальный объект `yunmo` для: создания и управления виджетами GUI (добавляются в правую панель плагинов главного окна), чтения/записи содержимого редактора, вызова внешних библиотек Python (numpy, openpyxl, requests и т.д.), а также использования расширений Node.js (встроенный require: fs, path, http, npm-модули).

> **Примечание:** Yunmo Note больше не поддерживает пакетные плагины .bat и плагины VBScript .vbs; поддерживаются только плагины Node.js (.js/.mjs) и плагины стилей .qss.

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

### Виджеты GUI Node.js

Плагины могут добавлять виджеты Qt в правую панель плагинов главного окна. Поддерживаются следующие типы виджетов: QLabel, QPushButton, QLineEdit, QPlainTextEdit, QTextEdit, QCheckBox, QComboBox, QSpinBox, QListWidget. Событие клика по кнопке называется `click_<handle>`.

#### Пример виджета GUI
```javascript
// gui-demo.js
async function main() {
  const status = await yunmo.createWidget('QLabel', { text: '' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Введите текст…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Посчитать' });
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    await yunmo.setText(status, 'Символов: ' + text.length);
  });
}
main();
```

### Вызов внешних библиотек Python

С помощью метода `yunmo.pyImport(module)` плагин может импортировать внешнюю библиотеку Python (numpy, openpyxl, requests и т.д.) и вызывать её функции. Метод возвращает объект-прокси, через который можно обращаться к атрибутам и методам библиотеки.

#### Пример вызова библиотеки Python
```javascript
// python-demo.js
async function main() {
  const np = await yunmo.pyImport('numpy');
  const arr = np['array']([1, 2, 3, 4, 5]);
  const mean = await arr['mean']();
  yunmo.log('numpy mean = ' + mean);
}
```

### Справочник API yunmo

| Метод | Описание |
| --- | --- |
| `log(...args)` | Вывод лога |
| `getEditorText()` / `setEditorText(text)` | Чтение/запись содержимого редактора |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Операции с выделением |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Получить/установить позицию курсора (блок начиная с 0) |
| `getBlockCount()` | Общее количество строк (блоков) в документе |
| `getLineText(line)` | Прочитать содержимое заданной строки |
| `getEditorPath()` | Путь к текущему файлу |
| `createWidget(type, props)` | Создать виджет, возвращает дескриптор (props: text/placeholder/checked) |
| `setText(handle, text)` / `getText(handle)` | Задать/получить текст виджета |
| `setWidgetProperty(handle, prop, value)` | Задать свойство виджета (enabled/visible/tooltip и т.д.) |
| `getWidgetProperty(handle, prop)` | Прочитать свойство виджета (enabled/visible/tooltip и т.д.) |
| `setWidgetItems(handle, items)` | Задать элементы QComboBox/QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Получить/установить текущий индекс выбора |
| `getCurrentItemText(handle)` | Получить текст текущего выбранного элемента |
| `addToLayout(handle, index?)` | Поместить виджет в панель плагинов |
| `clearPluginPanel()` | Очистить все виджеты в панели плагинов |
| `on(name, handler)` | Прослушивать события хоста (например, клик `click_<handle>`) |
| `showMessage(level, title, text)` | Показать окно сообщения (level: info/warning/question/critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Получить/установить заголовок главного окна |
| `readFile(path)` / `writeFile(path, content)` | Читать/записывать файлы через хост-процесс (кроссплатформенно) |
| `pyImport(moduleName)` | Импортировать внешнюю библиотеку Python, возвращает объект-прокси |
| `pyCall(handle, args)` | Вызвать импортированный объект Python |
| `pyExecute(code)` | Выполнить произвольный код Python, возвращает repr |
| `finish(result)` | Завершить плагин и вернуть результат |

### Установка и использование плагинов

1. **Разместите файл плагина**: Поместите файл (.js/.mjs) в директорию `plugins/`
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