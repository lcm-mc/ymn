# Yunmo Note - Un editor di testo implementato in Python

[中文(简体)](README.MD) | [中文(繁體)](README-CHI.MD) | [English](README-ENG.MD) | [Deutsch](README-GER.MD) | [français](README-FRA.MD) | **italiano** | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | [Português](README-POR.MD) | [한국어](README-KOR.MD)

---

**Questa versione è un refactoring del Yunmo Note originale**

## Dipendenze:
#### Per utilizzare la funzione di controllo sintattico è necessaria una versione compatibile con Java 21; per utilizzare la funzione plugin è necessaria una versione compatibile con Node.js v24.19.0; per installare plugin che dipendono da librerie Python di terze parti è necessaria una versione compatibile con Python 3.14.0.
#### Le versioni sopra indicate sono versioni delle dipendenze verificate; altre versioni non ne garantiscono la stabilità.

## Funzionalità

### 1. Supporto alla evidenziazione della sintassi
Supporta l'evidenziazione della sintassi per i seguenti formati di file:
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
- Controllo ortografico per tutte le lingue supportate da Language Tool (inclusa la marcatura degli errori ortografici con sottolineatura ondulata rossa)


### 2. Controllo sintattico
Il controllo sintattico è fornito per i seguenti formati, utilizzando librerie diverse, ma per la maggior parte tree-sitter:
- JSON - verifica la validità sintattica
- YAML - verifica la validità sintattica
- XML - verifica la corrispondenza dei tag
- HTML - verifica la corrispondenza dei tag
- CSS - verifica la validità sintattica
- INI - verifica il formato di sezioni e coppie chiave-valore
- Markdown - verifica la sintassi di base
- htm - riutilizza HTML
- py - verifica la sintassi con ast.parse
- js - verifica con node --check (ritorna a euristiche sulle parentesi quando Node non è disponibile)
- vbs
- bat
- qss

### 3. Sistema di plugin
- Supporta plugin Node.js (.js/.mjs) (basati sull'ambiente Node.js)
- I plugin Node.js possono aggiungere controlli GUI, manipolare l'editor e chiamare librerie Python esterne ed estensioni Node.js
- Supporta plugin di stile .qss
- Fornisce gestione ed esecuzione dei plugin

### 4. Interfaccia utente
- Temi scuro/predefinito personalizzabili
- Funzionalità di ricerca e sostituzione
- Impostazioni dei caratteri
- Elenco dei file aperti di recente
- Barra di stato che mostra formato del file e posizione del cursore

### 5. Gestione della configurazione
- Salva e ripristina le dimensioni della finestra
- Salva e ripristina le impostazioni dei caratteri
- Salva e ripristina la selezione del tema
- Gestisce i file aperti di recente

### 6. Supporto alla localizzazione multilingue dell'interfaccia

<details>
<summary>Clicca per espandere / comprimere l'elenco delle lingue (92 lingue in totale)</summary>

1. Cinese semplificato (Cina continentale)
2. Cinese tradizionale (Hong Kong, Cina)
3. Cinese tradizionale (Taiwan, Cina)
4. Cinese classico (Huaxia)
5. Inglese antico (inglese shakespeariano)
6. Inglese (Stati Uniti)
7. Inglese (Regno Unito, moderno)
8. Tedesco (Germania)
9. Tedesco (Austria)
10. Russo
11. Francese
12. Spagnolo
13. Giapponese
14. Coreano
15. Finlandese
16. Polacco
17. Latino
18. Tibetano
19. Arabo
20. Manciù (traslitterazione)
21. Hmong (Hmong bianco)
22. Zhuang
23. Zulu
24. Ceco (Repubblica Ceca)
25. Svedese (Svezia)
26. Italiano (Italia)
27. Portoghese (Brasile)
28. Portoghese (Portogallo)
29. Olandese (Paesi Bassi)
30. Turco (Turchia)
31. Vietnamita (Vietnam)
32. Hindi (India)
33. Bengalese (Bangladesh)
34. Thai (Thailandia)
35. Indonesiano (Indonesia)
36. Malese (Malaysia)
37. Ebraico (Israele)
38. Persiano (Iran)
39. Urdu (Pakistan)
40. Tamil (India)
41. Telugu (India)
42. Lao (Laos)
43. Khmer (Cambogia)
44. Birmano (Myanmar)
45. Singalese (Sri Lanka)
46. Nepalese (Nepal)
47. Punjabi (India)
48. Gujarati (India)
49. Kannada (India)
50. Malayalam (India)
51. Odia (India)
52. Assamese (India)
53. Bhojpuri (India)
54. Sindhi (India)
55. Ucraino (Ucraina)
56. Rumeno (Romania)
57. Ungherese (Ungheria)
58. Greco (Grecia)
59. Bulgaro (Bulgaria)
60. Serbo (Serbia)
61. Croato (Croazia)
62. Slovacco (Slovacchia)
63. Sloveno (Slovenia)
64. Lituano (Lituania)
65. Lettone (Lettonia)
66. Estone (Estonia)
67. Islandese (Islanda)
68. Maltese (Malta)
69. Irlandese (Irlanda)
70. Gallese (Regno Unito)
71. Gaelico scozzese (Regno Unito)
72. Cornico (Regno Unito)
73. Bretone (Francia)
74. Occitano (Francia)
75. Corso (Francia)
76. Tedesco svizzero (Svizzera)
77. Alemanno (Svizzera)
78. Romancio (Svizzera)
79. Frisone (Paesi Bassi)
80. Lussemburghese (Lussemburgo)
81. Faroese (Isole Fær Øer)
82. Groenlandese (Groenlandia)
83. Samoano (Samoa)
84. Tongano (Tonga)
85. Māori (Nuova Zelanda)
86. Tuvaluano (Tuvalu)
87. Sami di Inari (Finlandia)
88. Sami meridionale
89. Sami settentrionale
90. Hawaiano (Stati Uniti)
91. Cherokee (Stati Uniti)
92. Cinese Wu (Ningbo)

Nota: tra i suddetti file di traduzione, le lingue principali sono per lo più tradotte da esseri umani, mentre le lingue minoritarie utilizzano la traduzione AI, con il modello: deepseek v4-flash; le lingue goliardiche/di scherzo come il dialetto di Ningbo sono tradotte interamente da esseri umani.

</details>

### 7. Supporto al controllo grammaticale e ortografico in linguaggio naturale
#### Supporta le seguenti lingue


| Lingua | Dialetti/varianti supportati |
| :--- | :--- |
| **Inglese (en)** | Australia (AU), Canada (CA), Regno Unito (GB), Nuova Zelanda (NZ), Sudafrica (ZA), Stati Uniti (US) |
| **Tedesco (de)** | Austria (AT), Germania (DE), Svizzera (CH) |
| **Francese (fr)** | Belgio (BE), Canada (CA), Svizzera (CH) |
| **Portoghese (pt)** | Angola (AO), Brasile (BR), Mozambico (MZ), Portogallo (PT) |
| **Spagnolo (es)** | Supporta l'uso del "voseo" |
| **Olandese (nl)** | Belgio (BE) |
| **Catalano (ca)** | Balearico (Balearic), Valenciano (Valencian) |

---

## Guida allo sviluppo di plugin

### Scrittura di plugin Node.js

I plugin Node.js sono scritti in JavaScript e vengono eseguiti in un sottoprocesso `node` separato. I plugin si collegano al programma principale tramite l'oggetto globale `yunmo` e possono:

- Creare e manipolare **controlli GUI** (aggiunti al pannello dei plugin sul lato destro della finestra principale)
- Leggere/scrivere il **contenuto dell'editor** corrente, nonché operazioni più fini su selezione/cursore/riga
- Chiamare **librerie Python esterne** (numpy, openpyxl, requests, ...)
- Utilizzare **estensioni Node.js** (`require` nativo: fs, path, http, moduli npm, ...)
- Accedere a **sessione/configurazione**, **capacità di sistema** (appunti, variabili d'ambiente, esecuzione di comandi, apertura di file e URL), **miglioramenti del file system** e **finestre di dialogo UI integrate** (i permessi corrispondenti devono essere dichiarati nell'intestazione del plugin)

#### Ambiente dei plugin

- Node.js deve essere installato e aggiunto al PATH.
- Posiziona i file dei plugin nella cartella `plugins/` della directory corrente, con estensione `.js` o `.mjs`.
- All'esecuzione del plugin, `globalThis.yunmo` è pronto.

#### Modello di autorizzazione (autorizzazione dichiarativa)

Le capacità di base (lettura/scrittura dell'editor, gestione dei controlli, `pyImport`, ecc.) sono aperte a tutti i plugin per impostazione predefinita. Le **capacità ad alto privilegio** (lettura/scrittura della configurazione, appunti, variabili d'ambiente, esecuzione di comandi, miglioramenti del file system, apertura di file/URL, finestre di dialogo UI integrate) richiedono di dichiarare `@permission <nome>` nell'intestazione del file del plugin prima che il processo principale le consenta; i permessi non dichiarati verranno rifiutati e restituiranno un errore `missing permission`.

```javascript
/**
 * Esempio di dichiarazione dei permessi: basta commentare i permessi utilizzati all'inizio del file
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| Nome del permesso | API consentite |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})` (esecuzione di comandi esterni) |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> Un esempio completo che copre tutte le nuove API e le dichiarazioni dei permessi si trova in `src/plugins/example_advanced.js`.

#### Esempio: plugin Node.js di base

```javascript
// hello-world.js
// Utilizzo dei moduli integrati di Node.js (estensioni Node.js)
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // Lettura del contenuto dell'editor
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### Esempio: aggiunta di controlli GUI

I plugin Node.js possono aggiungere controlli al pannello dei plugin sul lato destro della finestra principale. Gli eventi di clic sui controlli vengono inviati al plugin nella forma `click_<handle>`.

```javascript
// gui-demo.js
async function main() {
  // Creazione di un'etichetta e un pulsante, ottenendo gli handle dei controlli
  const status = await yunmo.createWidget('QLabel', { text: 'Seleziona un file' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Inserisci contenuto…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Conta parole' });

  // Inserimento dei controlli nel pannello dei plugin
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // Ascolto degli eventi di clic sul pulsante (click_<handle>)
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `Inserite ${words} parole, ${text.length} caratteri`);
  });
}
main();
```

> Nota: `createWidget` restituisce un handle del controllo; `click_<handle>` corrisponde al nome dell'evento di clic del controllo.

Tipi di controlli supportati: `QLabel`, `QPushButton`, `QLineEdit`, `QPlainTextEdit`, `QTextEdit`, `QCheckBox`, `QComboBox`, `QSpinBox`, `QListWidget`.

#### Esempio: chiamata a librerie Python esterne

```javascript
// python-demo.js
async function main() {
  // Importazione di una libreria Python esterna (deve essere installata)
  const np = await yunmo.pyImport('numpy');

  // Chiamate di metodi: await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // Accesso agli attributi: await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` restituisce un **proxy concatenato lazy**: `await obj.attr` ottiene un attributo, `await obj.method(args)` chiama un metodo; quando è necessario passare un oggetto proxy come argomento a un'altra chiamata Python, basta passare direttamente il proxy. Quando un oggetto non è più necessario, è possibile rilasciare l'handle con `yunmo.pyRelease(obj._handle)`.

#### Esempio: nuove API e dichiarazioni dei permessi

Le API ad alto privilegio richiedono che i permessi siano dichiarati all'inizio del file; l'esempio seguente mostra l'utilizzo delle nuove capacità come miglioramenti dell'editor, configurazione, appunti e file system (vedi `src/plugins/example_advanced.js` per un esempio completo):

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // Miglioramenti dell'editor (nessun permesso richiesto)
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('Testo sostituito');

  // Sessione / configurazione (@permission config)
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // Appunti (@permission clipboard)
  await yunmo.clipboardWrite('Dal plugin');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // File system (@permission filesystem)
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('Voci della directory del plugin: ' + entries.length);

  // Esecuzione di comandi esterni / variabili d'ambiente (richiede rispettivamente @permission exec / env)
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### Panoramica dell'API yunmo

**Base (nessun permesso richiesto)**

| Metodo | Descrizione |
| --- | --- |
| `log(...args)` | Output dei log |
| `getEditorText()` / `setEditorText(text)` | Lettura/scrittura del contenuto dell'editor |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Operazioni sulla selezione |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Ottieni/posiziona il cursore (block inizia da 0) |
| `getBlockCount()` | Numero totale di righe (blocchi) del documento |
| `getLineText(line)` | Legge il contenuto di una riga specificata |
| `getEditorPath()` | Percorso del file corrente |
| `getCharacterCount()` | Numero totale di caratteri del documento |
| `getSelection()` / `setSelection(start, end)` | Lettura/impostazione della selezione ({start, end, text}) |
| `insertTextAt(position, text)` | Inserisce testo in una posizione specificata del documento |
| `getDocumentModified()` / `setDocumentModified(bool)` | Lettura/impostazione del flag "non salvato" del documento |
| `createWidget(type, props)` | Crea un controllo, restituisce un handle (props supporta text / placeholder / checked) |
| `setText(handle, text)` / `getText(handle)` | Lettura/impostazione del testo del controllo |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | Imposta/legge le proprietà del controllo (enabled / visible / tooltip, ecc.) |
| `setWidgetItems(handle, items)` | Imposta gli elementi per QComboBox / QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Lettura/impostazione dell'indice selezionato corrente |
| `getCurrentItemText(handle)` | Legge il testo dell'elemento selezionato corrente |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | Lettura/impostazione dello stato di selezione di QCheckBox |
| `addToLayout(handle, index?)` | Inserisce un controllo nel pannello dei plugin |
| `clearPluginPanel()` | Svuota i controlli del pannello dei plugin |
| `on(name, handler)` / `off(name, handler?)` | Ascolta/rimuove eventi del processo principale (come clic sul controllo `click_<handle>`, commutazione `switch_<handle>`, modifica del testo `change_<handle>`, casella di controllo `toggled_<handle>`) |
| `showMessage(level, title, text)` | Mostra una finestra di messaggio (level: info / warning / question / critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Lettura/impostazione del titolo della finestra principale |
| `getSystemInfo()` | Ottiene informazioni sull'ambiente di sistema / Python / Node |
| `getPluginInfo()` | Ottiene percorso, nome e altri metadati del plugin corrente |
| `getLanguage()` | Ottiene il codice della lingua dell'interfaccia corrente |
| `getCurrentFileFormat()` | Formato del documento corrente (json / md / html ...) |
| `getAppTitle()` | Titolo della finestra principale |
| `readFile(path)` / `writeFile(path, content)` | Lettura/scrittura di file tramite il processo principale (multipiattaforma) |
| `pyImport(moduleName)` | Importa una libreria Python esterna, restituisce un oggetto proxy |
| `pyCall(handle, args)` | Chiama un oggetto Python importato, restituisce un valore grezzo o un proxy oggetto |
| `pyExecute(code)` | Esegue codice Python arbitrario, restituisce `repr` |
| `pyRelease(handle)` | Rilascia un handle di oggetto Python non più utilizzato (recupera memoria) |
| `finish(result)` | Termina il plugin e restituisce un risultato |

**Richiede permessi dichiarati (vedi il modello di autorizzazione sopra)**

| Metodo | Permesso richiesto | Descrizione |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | Lettura/scrittura della configurazione dell'applicazione (restituisce tutto se key è omesso) |
| `getRecentFiles()` | `config` | Elenco dei file aperti di recente |
| `clipboardRead()` | `clipboard` | Legge gli appunti di sistema |
| `clipboardWrite(text)` | `clipboard` | Scrive negli appunti di sistema |
| `getEnv(name?)` | `env` | Legge le variabili d'ambiente (restituisce tutto se name è omesso) |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | Esegue un comando esterno, restituisce `{code, stdout, stderr}` |
| `listDir(path)` | `filesystem` | Elenca una directory, restituisce un array di voci (con is_dir / size) |
| `pathExists(path)` | `filesystem` | Verifica se un percorso esiste |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | Lettura/scrittura binaria (base64) |
| `appendFile(path, content)` | `filesystem` | Aggiunge testo |
| `moveFile(src, dst)` | `filesystem` | Sposta/rinomina |
| `removeFile(path)` | `filesystem` | Elimina un file o una directory |
| `openUrl(url)` | `open` | Apre un URL con il browser predefinito del sistema |
| `openFile({path, app?})` | `open` | Apre un file con il programma predefinito del sistema (o un'app specificata) |
| `openFileDialog({title?, dir?, filter?})` | `ui` | Finestra di apertura file, restituisce il percorso (stringa vuota se annullato) |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | Finestra di salvataggio file, restituisce il percorso |
| `inputDialog({title?, label?, default?})` | `ui` | Finestra di input, restituisce `{ok, text}` |
| `showStatusMessage(text, timeout?)` | `ui` | Mostra un messaggio temporaneo nella barra di stato inferiore |
| `showAlert({level, title, text})` | `ui` | Mostra una finestra di messaggio (level: info / warning / critical / question) |

> Quando un permesso non è dichiarato, i metodi protetti sopra riportati rifiuteranno la Promise, e il messaggio di errore conterrà `missing permission`.

#### Installazione e utilizzo dei plugin

1. **Posizionamento dei file dei plugin**: inserisci i file dei plugin (.js/.mjs) nella cartella `plugins/` della directory corrente
2. **Caricamento nell'applicazione**:
   - Apri Yunmo Note
   - Seleziona "Plugin" → "Carica plugin" dalla barra dei menu
   - Seleziona il file del tuo plugin
3. **Esecuzione del plugin**:
   - Seleziona "Plugin" → "Esegui plugin" dalla barra dei menu
   - Seleziona il plugin da eseguire nella finestra di dialogo che appare
4. **Gestione dei plugin**:
   - Seleziona "Plugin" → "Gestione plugin" dalla barra dei menu
   - Puoi visualizzare, aggiornare ed eliminare i plugin installati

> Yunmo Note ha interrotto il supporto per i plugin batch `.bat` e i plugin VBScript `.vbs`, mantenendo solo i plugin Node.js (.js/.mjs) e i plugin di stile .qss.

#### Note sulla sicurezza dei plugin

1. **Esegui solo plugin affidabili**: i plugin possono accedere al tuo file system e alla rete
2. **Ispeziona il codice sorgente**: ispeziona sempre il codice sorgente del plugin prima di eseguirlo
3. **Controllo dei permessi**: i plugin ottengono le corrispondenti capacità ad alto privilegio (`config` / `exec` / `filesystem` / `clipboard`, ecc.) solo dopo averle dichiarate nell'intestazione del file; le capacità di base sono aperte per impostazione predefinita. Prima di installare plugin da fonti sconosciute, verifica che le loro dichiarazioni `@permission` corrispondano alle tue aspettative. Nonostante l'autorizzazione dichiarativa, i plugin vengono comunque eseguiti con i privilegi di sistema dell'utente che esegue il programma. Non eseguire plugin di provenienza sconosciuta!!!
4. **Limitazioni della sandbox**: alcuni sistemi possono imporre restrizioni di sicurezza aggiuntive all'esecuzione di script

---

## Ringraziamenti

- Grazie ad [Alibaba Iconfont](https://www.iconfont.cn) per la fornitura di risorse di icone gratuite
- Grazie a [Lanzou Cloud](https://lanzou.com) per la fornitura di servizi di archiviazione file gratuiti
- Grazie a tutti gli sponsor
- Grazie a tutti i tester e agli utenti che hanno fornito feedback
##### Elenco dei ringraziamenti agli sponsor
###### Nessuno al momento

---

## Donazioni
 Se ritieni che Yunmo Note sia utile, sei invitato a [donare](https://afdian.com/a/hotsmp) per sostenere lo sviluppo.
 Inoltre, se hai suggerimenti o commenti, sei anche invitato a contattarmi tramite [l'email personale dell'autore](mailto:liuchimo@outlook.com)

---

## Licenza
###### Apache License 2.0

---

## Dichiarazioni legali e termini e condizioni (T&C)
#### Dovresti leggere questa sezione prima di utilizzare il software binario di questo progetto o di distribuire il codice sorgente del progetto.

1. Questo progetto è concesso in licenza sotto la Apache License 2.0. Dovresti aver ricevuto una copia della Apache License 2.0 con questo progetto; in caso contrario, consulta [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)
2. Quando utilizzi, copi, modifichi o distribuisci questo progetto in qualsiasi forma (inclusi codice sorgente e codice oggetto), devi rispettare i termini della Apache License 2.0.
3. Qualsiasi controversia derivante da o relativa a questo progetto sarà risolta attraverso trattative amichevoli tra le parti; se non viene raggiunto un accordo entro trenta giorni dalla data in cui una parte notifica per iscritto all'altra parte, ciascuna parte può intentare una causa presso il tribunale popolare competente del luogo di residenza abituale dell'attuale principale manutentore di questo progetto.
4. La conclusione, la validità, l'interpretazione, l'esecuzione e la risoluzione delle controversie del presente documento sono disciplinate dalla legge della regione continentale della Repubblica Popolare Cinese (esclusa la legge di Hong Kong, Macao e Taiwan).


###### Copyright © LCM_MC 2026. Tutti i diritti non espressamente concessi sono riservati.
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
