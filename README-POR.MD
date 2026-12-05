# Yunmo Note - Um editor de texto implementado em Python

[中文(简体)](README.MD) | [中文(繁體)](README-CHI.MD) | [English](README-ENG.MD) | [Deutsch](README-GER.MD) | [français](README-FRA.MD) | [italiano](README-ITA.MD) | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | **Português** | [한국어](README-KOR.MD)

---

**Esta versão é uma refatoração do Yunmo Note original**

## Dependências:
#### Para usar a função de verificação de sintaxe, é necessária uma versão compatível com Java 21; para usar a função de plugins, é necessária uma versão compatível com Node.js v24.19.0; para instalar plugins que dependem de bibliotecas Python de terceiros, é necessária uma versão compatível com Python 3.14.0.
#### As versões acima são versões de dependências verificadas; outras versões não têm estabilidade garantida.

## Funcionalidades

### 1. Suporte a realce de sintaxe
Suporta realce de sintaxe para os seguintes formatos de arquivo:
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
- Verificação ortográfica para todos os idiomas suportados pelo Language Tool (incluindo marcação de erros ortográficos com sublinhado ondulado vermelho)


### 2. Verificação de sintaxe
A verificação de sintaxe é fornecida para os seguintes formatos, usando bibliotecas diferentes, mas principalmente tree-sitter:
- JSON - verifica a validade da sintaxe
- YAML - verifica a validade da sintaxe
- XML - verifica a correspondência de tags
- HTML - verifica a correspondência de tags
- CSS - verifica a validade da sintaxe
- INI - verifica o formato de seções e pares chave-valor
- Markdown - verifica a sintaxe básica
- htm - reutiliza HTML
- py - verifica a sintaxe com ast.parse
- js - verifica com node --check (recorre a heurísticas de parênteses quando o Node não está disponível)
- vbs
- bat
- qss

### 3. Sistema de plugins
- Suporta plugins Node.js (.js/.mjs) (baseados no ambiente Node.js)
- Os plugins Node.js podem adicionar controles GUI, manipular o editor e chamar bibliotecas Python externas e extensões Node.js
- Suporta plugins de estilo .qss
- Fornece gestão e execução de plugins

### 4. Interface do usuário
- Temas escuro/padrão personalizáveis
- Funcionalidade de localizar e substituir
- Configurações de fonte
- Lista de arquivos abertos recentemente
- Barra de status exibindo formato do arquivo e posição do cursor

### 5. Gestão de configuração
- Salva e restaura o tamanho da janela
- Salva e restaura as configurações de fonte
- Salva e restaura a seleção de tema
- Gere os arquivos abertos recentemente

### 6. Suporte à localização multilíngue da interface

<details>
<summary>Clique para expandir / recolher a lista de idiomas (92 idiomas no total)</summary>

1. Chinês simplificado (China continental)
2. Chinês tradicional (Hong Kong, China)
3. Chinês tradicional (Taiwan, China)
4. Chinês clássico (Huaxia)
5. Inglês antigo (inglês shakespeariano)
6. Inglês (Estados Unidos)
7. Inglês (Reino Unido, moderno)
8. Alemão (Alemanha)
9. Alemão (Áustria)
10. Russo
11. Francês
12. Espanhol
13. Japonês
14. Coreano
15. Finlandês
16. Polonês
17. Latim
18. Tibetano
19. Árabe
20. Manchu (transliteração)
21. Hmong (Hmong branco)
22. Zhuang
23. Zulu
24. Tcheco (República Tcheca)
25. Sueco (Suécia)
26. Italiano (Itália)
27. Português (Brasil)
28. Português (Portugal)
29. Holandês (Países Baixos)
30. Turco (Turquia)
31. Vietnamita (Vietnã)
32. Hindi (Índia)
33. Bengali (Bangladesh)
34. Tailandês (Tailândia)
35. Indonésio (Indonésia)
36. Malaio (Malásia)
37. Hebraico (Israel)
38. Persa (Irã)
39. Urdu (Paquistão)
40. Tâmil (Índia)
41. Telugu (Índia)
42. Lao (Laos)
43. Khmer (Camboja)
44. Birmanês (Mianmar)
45. Cingalês (Sri Lanka)
46. Nepalês (Nepal)
47. Punjabi (Índia)
48. Guzerate (Índia)
49. Canarês (Índia)
50. Malaiala (Índia)
51. Oriá (Índia)
52. Assamês (Índia)
53. Bhojpuri (Índia)
54. Sindi (Índia)
55. Ucraniano (Ucrânia)
56. Romeno (Romênia)
57. Húngaro (Hungria)
58. Grego (Grécia)
59. Búlgaro (Bulgária)
60. Sérvio (Sérvia)
61. Croata (Croácia)
62. Eslovaco (Eslováquia)
63. Esloveno (Eslovênia)
64. Lituano (Lituânia)
65. Letão (Letônia)
66. Estoniano (Estônia)
67. Islandês (Islândia)
68. Maltês (Malta)
69. Irlandês (Irlanda)
70. Galês (Reino Unido)
71. Gaélico escocês (Reino Unido)
72. Córnico (Reino Unido)
73. Bretão (França)
74. Occitano (França)
75. Corso (França)
76. Alemão suíço (Suíça)
77. Alemânico (Suíça)
78. Romanche (Suíça)
79. Frísio (Países Baixos)
80. Luxemburguês (Luxemburgo)
81. Feroês (Ilhas Faroé)
82. Groenlandês (Groenlândia)
83. Samoano (Samoa)
84. Tonganês (Tonga)
85. Maori (Nova Zelândia)
86. Tuvaluano (Tuvalu)
87. Sami de Inari (Finlândia)
88. Sami do Sul
89. Sami do Norte
90. Havaiano (Estados Unidos)
91. Cherokee (Estados Unidos)
92. Chinês Wu (Ningbo)

Nota: entre os arquivos de tradução acima, os idiomas majoritários são em sua maioria traduzidos por humanos, enquanto os idiomas minoritários utilizam tradução por IA, com o modelo: deepseek v4-flash; idiomas de piada/integração como o dialeto de Ningbo são traduzidos inteiramente por humanos.

</details>

### 7. Suporte à verificação gramatical e ortográfica em linguagem natural
#### Suporta os seguintes idiomas


| Idioma | Dialetos/variantes suportados |
| :--- | :--- |
| **Inglês (en)** | Austrália (AU), Canadá (CA), Reino Unido (GB), Nova Zelândia (NZ), África do Sul (ZA), Estados Unidos (US) |
| **Alemão (de)** | Áustria (AT), Alemanha (DE), Suíça (CH) |
| **Francês (fr)** | Bélgica (BE), Canadá (CA), Suíça (CH) |
| **Português (pt)** | Angola (AO), Brasil (BR), Moçambique (MZ), Portugal (PT) |
| **Espanhol (es)** | Suporta o uso de "voseo" |
| **Holandês (nl)** | Bélgica (BE) |
| **Catalão (ca)** | Balear (Balearic), Valenciano (Valencian) |

---

## Guia de desenvolvimento de plugins

### Escrevendo plugins Node.js

Os plugins Node.js são escritos em JavaScript e executados em um subprocesso `node` separado. Os plugins se conectam ao programa principal através do objeto global `yunmo`, e podem:

- Criar e manipular **controles GUI** (adicionados ao painel de plugins no lado direito da janela principal)
- Ler/escrever o **conteúdo do editor** atual, bem como operações mais refinadas de seleção/cursor/linha
- Chamar **bibliotecas Python externas** (numpy, openpyxl, requests, ...)
- Usar **extensões Node.js** (`require` nativo: fs, path, http, módulos npm, ...)
- Acessar **sessão/configuração**, **capacidades do sistema** (área de transferência, variáveis de ambiente, execução de comandos, abertura de arquivos e URLs), **melhorias do sistema de arquivos** e **diálogos de UI integrados** (as permissões correspondentes devem ser declaradas no cabeçalho do plugin)

#### Ambiente de plugins

- O Node.js deve estar instalado e adicionado ao PATH.
- Coloque os arquivos de plugin na pasta `plugins/` do diretório atual, com extensão `.js` ou `.mjs`.
- No momento da execução do plugin, `globalThis.yunmo` está pronto.

#### Modelo de permissões (autorização declarativa)

As capacidades básicas (leitura/escrita do editor, gerenciamento de controles, `pyImport`, etc.) estão abertas a todos os plugins por padrão. As **capacidades de alto privilégio** (leitura/escrita de configuração, área de transferência, variáveis de ambiente, execução de comandos, melhorias do sistema de arquivos, abertura de arquivos/URLs, diálogos de UI integrados) exigem que você declare `@permission <nome>` no cabeçalho do arquivo do plugin antes que o processo principal as permita; permissões não declaradas serão negadas e retornarão um erro `missing permission`.

```javascript
/**
 * Exemplo de declaração de permissões: basta comentar as permissões usadas no início do arquivo
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| Nome da permissão | APIs permitidas |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})` (executar comandos externos) |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> Um exemplo completo cobrindo todas as novas APIs e declarações de permissões pode ser encontrado em `src/plugins/example_advanced.js`.

#### Exemplo: plugin Node.js básico

```javascript
// hello-world.js
// Usar módulos internos do Node.js (extensões Node.js)
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // Ler o conteúdo do editor
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### Exemplo: adicionar controles GUI

Os plugins Node.js podem adicionar controles ao painel de plugins no lado direito da janela principal. Os eventos de clique dos controles são enviados ao plugin na forma `click_<handle>`.

```javascript
// gui-demo.js
async function main() {
  // Criar um rótulo e um botão, obtendo os handles dos controles
  const status = await yunmo.createWidget('QLabel', { text: 'Selecione um arquivo' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Digite o conteúdo…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Contar palavras' });

  // Colocar os controles no painel de plugins
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // Ouvir eventos de clique do botão (click_<handle>)
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `Digitadas ${words} palavras, ${text.length} caracteres`);
  });
}
main();
```

> Nota: `createWidget` retorna um handle de controle; `click_<handle>` corresponde ao nome do evento de clique do controle.

Tipos de controles suportados: `QLabel`, `QPushButton`, `QLineEdit`, `QPlainTextEdit`, `QTextEdit`, `QCheckBox`, `QComboBox`, `QSpinBox`, `QListWidget`.

#### Exemplo: chamar bibliotecas Python externas

```javascript
// python-demo.js
async function main() {
  // Importar uma biblioteca Python externa (deve estar instalada)
  const np = await yunmo.pyImport('numpy');

  // Chamadas de métodos: await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // Acesso a atributos: await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` retorna um **proxy encadeado preguiçoso**: `await obj.attr` obtém um atributo, `await obj.method(args)` chama um método; quando precisar passar um objeto proxy como argumento para outra chamada Python, basta passar o proxy diretamente. Quando um objeto não for mais necessário, você pode liberar o handle com `yunmo.pyRelease(obj._handle)`.

#### Exemplo: novas APIs e declarações de permissões

As APIs de alto privilégio exigem que as permissões sejam declaradas no início do arquivo; o exemplo a seguir demonstra o uso de novas capacidades, como melhorias do editor, configuração, área de transferência e sistema de arquivos (consulte `src/plugins/example_advanced.js` para um exemplo completo):

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // Melhorias do editor (nenhuma permissão necessária)
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('Texto substituído');

  // Sessão / configuração (@permission config)
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // Área de transferência (@permission clipboard)
  await yunmo.clipboardWrite('Do plugin');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // Sistema de arquivos (@permission filesystem)
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('Entradas do diretório do plugin: ' + entries.length);

  // Executar comandos externos / variáveis de ambiente (requer @permission exec / env respectivamente)
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### Visão geral da API yunmo

**Básicas (nenhuma permissão necessária)**

| Método | Descrição |
| --- | --- |
| `log(...args)` | Exibir logs |
| `getEditorText()` / `setEditorText(text)` | Ler/escrever o conteúdo do editor |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Operações de seleção |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Obter/posicionar o cursor (block começa em 0) |
| `getBlockCount()` | Número total de linhas (blocos) do documento |
| `getLineText(line)` | Ler o conteúdo de uma linha especificada |
| `getEditorPath()` | Caminho do arquivo atual |
| `getCharacterCount()` | Número total de caracteres do documento |
| `getSelection()` / `setSelection(start, end)` | Ler/definir a seleção ({start, end, text}) |
| `insertTextAt(position, text)` | Inserir texto em uma posição especificada do documento |
| `getDocumentModified()` / `setDocumentModified(bool)` | Ler/definir o indicador de "não salvo" do documento |
| `createWidget(type, props)` | Criar um controle, retorna um handle (props suporta text / placeholder / checked) |
| `setText(handle, text)` / `getText(handle)` | Ler/definir o texto do controle |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | Definir/ler propriedades do controle (enabled / visible / tooltip, etc.) |
| `setWidgetItems(handle, items)` | Definir itens para QComboBox / QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Ler/definir o índice selecionado atual |
| `getCurrentItemText(handle)` | Ler o texto do item selecionado atual |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | Ler/definir o estado de marcação do QCheckBox |
| `addToLayout(handle, index?)` | Colocar um controle no painel de plugins |
| `clearPluginPanel()` | Limpar os controles do painel de plugins |
| `on(name, handler)` / `off(name, handler?)` | Ouvir/remover eventos do processo principal (como clique de controle `click_<handle>`, alternância `switch_<handle>`, alteração de texto `change_<handle>`, caixa de seleção `toggled_<handle>`) |
| `showMessage(level, title, text)` | Exibir uma caixa de mensagem (level: info / warning / question / critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Ler/definir o título da janela principal |
| `getSystemInfo()` | Obter informações do ambiente do sistema / Python / Node |
| `getPluginInfo()` | Obter caminho, nome e outros metadados do plugin atual |
| `getLanguage()` | Obter o código de idioma da interface atual |
| `getCurrentFileFormat()` | Formato do documento atual (json / md / html ...) |
| `getAppTitle()` | Título da janela principal |
| `readFile(path)` / `writeFile(path, content)` | Ler/escrever arquivos através do processo principal (multiplataforma) |
| `pyImport(moduleName)` | Importar uma biblioteca Python externa, retorna um objeto proxy |
| `pyCall(handle, args)` | Chamar um objeto Python importado, retorna um valor bruto ou proxy de objeto |
| `pyExecute(code)` | Executar código Python arbitrário, retorna `repr` |
| `pyRelease(handle)` | Liberar um handle de objeto Python não utilizado (recuperar memória) |
| `finish(result)` | Finalizar o plugin e retornar um resultado |

**Requer permissões declaradas (consulte o modelo de permissões acima)**

| Método | Permissão necessária | Descrição |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | Ler/escrever a configuração do aplicativo (retorna tudo se key for omitido) |
| `getRecentFiles()` | `config` | Lista de arquivos abertos recentemente |
| `clipboardRead()` | `clipboard` | Ler a área de transferência do sistema |
| `clipboardWrite(text)` | `clipboard` | Escrever na área de transferência do sistema |
| `getEnv(name?)` | `env` | Ler variáveis de ambiente (retorna tudo se name for omitido) |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | Executar um comando externo, retorna `{code, stdout, stderr}` |
| `listDir(path)` | `filesystem` | Listar um diretório, retorna uma matriz de entradas (com is_dir / size) |
| `pathExists(path)` | `filesystem` | Verificar se um caminho existe |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | Leitura/escrita binária (base64) |
| `appendFile(path, content)` | `filesystem` | Anexar texto |
| `moveFile(src, dst)` | `filesystem` | Mover/renomear |
| `removeFile(path)` | `filesystem` | Excluir um arquivo ou diretório |
| `openUrl(url)` | `open` | Abrir uma URL com o navegador padrão do sistema |
| `openFile({path, app?})` | `open` | Abrir um arquivo com o programa padrão do sistema (ou um app especificado) |
| `openFileDialog({title?, dir?, filter?})` | `ui` | Caixa de diálogo de abertura de arquivo, retorna o caminho (string vazia se cancelado) |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | Caixa de diálogo de salvamento de arquivo, retorna o caminho |
| `inputDialog({title?, label?, default?})` | `ui` | Caixa de diálogo de entrada, retorna `{ok, text}` |
| `showStatusMessage(text, timeout?)` | `ui` | Exibir uma mensagem temporária na barra de status inferior |
| `showAlert({level, title, text})` | `ui` | Exibir uma caixa de mensagem (level: info / warning / critical / question) |

> Quando uma permissão não é declarada, os métodos protegidos acima rejeitarão a Promise, e a mensagem de erro conterá `missing permission`.

#### Instalação e uso de plugins

1. **Colocar arquivos de plugin**: coloque os arquivos de plugin (.js/.mjs) na pasta `plugins/` do diretório atual
2. **Carregar no aplicativo**:
   - Abra o Yunmo Note
   - Selecione "Plugin" → "Carregar plugin" na barra de menus
   - Selecione o arquivo do seu plugin
3. **Executar o plugin**:
   - Selecione "Plugin" → "Executar plugin" na barra de menus
   - Selecione o plugin a executar na caixa de diálogo que aparece
4. **Gerenciar plugins**:
   - Selecione "Plugin" → "Gerenciamento de plugins" na barra de menus
   - Você pode visualizar, atualizar e excluir os plugins instalados

> O Yunmo Note descontinuou o suporte a plugins em lote `.bat` e plugins VBScript `.vbs`, mantendo apenas plugins Node.js (.js/.mjs) e plugins de estilo .qss.

#### Notas de segurança de plugins

1. **Execute apenas plugins confiáveis**: os plugins podem acessar seu sistema de arquivos e rede
2. **Inspecione o código-fonte**: certifique-se de inspecionar o código-fonte do plugin antes de executá-lo
3. **Controle de permissões**: os plugins só obtêm as capacidades de alto privilégio correspondentes (`config` / `exec` / `filesystem` / `clipboard`, etc.) após declará-las no cabeçalho do arquivo; as capacidades básicas estão abertas por padrão. Antes de instalar plugins de fontes desconhecidas, confirme se suas declarações `@permission` correspondem às suas expectativas. Apesar da autorização declarativa, os plugins ainda são executados com os privilégios de sistema do usuário que executa o programa. Não execute plugins de origem desconhecida!!!
4. **Limitações do sandbox**: alguns sistemas podem impor restrições de segurança adicionais à execução de scripts

---

## Agradecimentos

- Agradecemos à [Alibaba Iconfont](https://www.iconfont.cn) por fornecer recursos de ícones gratuitos
- Agradecemos ao [Lanzou Cloud](https://lanzou.com) por fornecer serviços gratuitos de armazenamento de arquivos
- Agradecemos a todos os patrocinadores
- Agradecemos a todos os testadores e usuários que forneceram feedback
##### Lista de agradecimento a patrocinadores
###### Nenhum no momento

---

## Doar
 Se você acha o Yunmo Note útil, você pode [doar](https://afdian.com/a/hotsmp) para apoiar o desenvolvimento.
 Além disso, se você tiver sugestões ou comentários, também pode entrar em contato comigo através do [e-mail pessoal do autor](mailto:liuchimo@outlook.com)

---

## Licença
###### Apache License 2.0

---

## Declaração legal e termos e condições (T&C)
#### Você deve ler esta seção antes de usar o software binário deste projeto ou distribuir o código-fonte do projeto.

1. Este projeto está licenciado sob a Apache License 2.0. Você deve ter recebido uma cópia da Apache License 2.0 com este projeto; caso contrário, consulte [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)
2. Quando você usar, copiar, modificar ou distribuir este projeto de qualquer forma (incluindo código-fonte e código-objeto), deverá cumprir os termos da Apache License 2.0.
3. Qualquer disputa decorrente de ou relacionada a este projeto será resolvida por meio de negociação amigável entre as partes; se nenhum acordo for alcançado dentro de trinta dias a partir da data em que uma parte notificar a outra por escrito, qualquer uma das partes poderá entrar com uma ação no tribunal popular competente do local de residência habitual do atual mantenedor principal deste projeto.
4. A celebração, validade, interpretação, execução e resolução de disputas deste documento serão regidas pelas leis da região continental da República Popular da China (excluindo as leis de Hong Kong, Macau e Taiwan).


###### Copyright © LCM_MC 2026. Todos os direitos não concedidos expressamente estão reservados.
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
