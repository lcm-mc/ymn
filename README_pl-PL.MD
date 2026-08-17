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
- Wtyczki Node.js (.js/.mjs) uruchamiane w podprocesie node z globalnym obiektem `yunmo`
- Wtyczki mogą dodawać widgety GUI do prawego panelu wtyczek okna głównego
- Wywoływanie zewnętrznych bibliotek Pythona (numpy, openpyxl, requests itd.) oraz rozszerzeń Node.js (require)
- Wtyczki stylów .qss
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

Yunmo Note obsługuje wtyczki Node.js (.js/.mjs). Są one uruchamiane w podprocesie node i korzystają z globalnego obiektu `yunmo`, aby: tworzyć i kontrolować widgety GUI (dodawane do prawego panelu wtyczek okna głównego), odczytywać i zapisywać zawartość edytora, wywoływać zewnętrzne biblioteki Pythona (numpy, openpyxl, requests itd.) oraz korzystać z rozszerzeń Node.js (natywne require: fs, path, http, moduły npm).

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

### Widgety GUI Node.js

Wtyczki mogą dodawać widgety Qt (QLabel, QPushButton, QLineEdit, QPlainTextEdit, QTextEdit, QCheckBox, QComboBox, QSpinBox, QListWidget) do prawego panelu wtyczek okna głównego. Nazwa zdarzenia kliknięcia to `click_<handle>`.

#### Przykład widgetu GUI
```javascript
// gui-demo.js
async function main() {
  const status = await yunmo.createWidget('QLabel', { text: '' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Wpisz tekst…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Policz' });
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    await yunmo.setText(status, 'Znaki: ' + text.length);
  });
}
main();
```

### Wywoływanie zewnętrznych bibliotek Pythona

Za pomocą `yunmo.pyImport(module)` wtyczka może importować zewnętrzną bibliotekę Pythona (np. numpy, openpyxl, requests) i korzystać z jej funkcji i metod jako obiektu proxy. Wywołania metod zwracają obiekty Promise.

#### Przykład z biblioteką numpy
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

### API obiektu yunmo

| Metoda | Opis |
|---|---|
| `log(...args)` | wypisz log |
| `getEditorText()` / `setEditorText(text)` | odczyt/zapis zawartości edytora |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | operacje na zaznaczeniu |
| `getCursorPosition()` / `setCursorPosition(block, column)` | pobierz/ustaw pozycję kursora (blok zaczyna się od 0) |
| `getBlockCount()` | całkowita liczba linii (bloków) w dokumencie |
| `getLineText(line)` | odczytaj zawartość danej linii |
| `getEditorPath()` | ścieżka bieżącego pliku |
| `createWidget(type, props)` | tworzy widget, zwraca uchwyt (props: text/placeholder/checked) |
| `setText(handle, text)` / `getText(handle)` | ustawia/pobiera tekst widgetu |
| `setWidgetProperty(handle, prop, value)` | ustawia właściwość widgetu (enabled/visible/tooltip itd.) |
| `getWidgetProperty(handle, prop)` | odczytaj właściwość widżetu (enabled/visible/tooltip itd.) |
| `setWidgetItems(handle, items)` | ustaw elementy QComboBox/QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | pobierz/ustaw bieżący indeks zaznaczenia |
| `getCurrentItemText(handle)` | pobierz tekst bieżąco wybranego elementu |
| `addToLayout(handle, index?)` | umieszcza widget w panelu wtyczek |
| `clearPluginPanel()` | wyczyść wszystkie widżety w panelu wtyczek |
| `on(name, handler)` | nasłuchuje zdarzeń hosta (np. kliknięcie `click_<handle>`) |
| `showMessage(level, title, text)` | pokaż okno komunikatu (level: info/warning/question/critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | pobierz/ustaw tytuł głównego okna |
| `readFile(path)` / `writeFile(path, content)` | czytaj/zapisuj pliki przez proces hosta (wieloplatformowo) |
| `pyImport(moduleName)` | importuje zewnętrzną bibliotekę Python, zwraca obiekt proxy |
| `pyCall(handle, args)` | wywołaj zaimportowany obiekt Pythona |
| `pyExecute(code)` | wykonaj dowolny kod Pythona, zwraca repr |
| `finish(result)` | kończy wtyczkę i zwraca wynik |

> **Uwaga:** Yunmo Note nie obsługuje już wtyczek wsadowych .bat ani wtyczek VBScript .vbs; obsługiwane są tylko wtyczki Node.js (.js/.mjs) i wtyczki stylów .qss.

### Instalacja i użytkowanie wtyczek

1. **Umieść plik wtyczki**: Włóż plik (.js/.mjs) do katalogu `plugins/`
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