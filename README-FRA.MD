# Yunmo Note - Un éditeur de texte implémenté en Python

[中文(简体)](README.MD) | [中文(繁體)](README-CHI.MD) | [English](README-ENG.MD) | [Deutsch](README-GER.MD) | **français** | [italiano](README-ITA.MD) | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | [Português](README-POR.MD) | [한국어](README-KOR.MD)

---

**Cette version est une refonte (refactoring) du Yunmo Note original**

## Dépendances :
#### Pour utiliser la fonction de vérification syntaxique, une version compatible Java 21 est requise ; pour utiliser la fonction de plugins, une version compatible Node.js v24.19.0 est requise ; pour installer des plugins dépendant de bibliothèques Python tierces, une version compatible Python 3.14.0 est requise.
#### Les versions ci-dessus sont des versions de dépendances vérifiées ; les autres versions ne sont pas garanties stables.

## Fonctionnalités

### 1. Prise en charge de la coloration syntaxique
Prend en charge la coloration syntaxique pour les formats de fichiers suivants :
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
- Vérification orthographique pour toutes les langues prises en charge par Language Tool (y compris le marquage des fautes d'orthographe par une vaguelette rouge)


### 2. Vérification syntaxique
Une vérification syntaxique est fournie pour les formats suivants, à l'aide de différentes bibliothèques, mais principalement tree-sitter :
- JSON - vérifie la validité syntaxique
- YAML - vérifie la validité syntaxique
- XML - vérifie la correspondance des balises
- HTML - vérifie la correspondance des balises
- CSS - vérifie la validité syntaxique
- INI - vérifie le format des sections et des paires clé-valeur
- Markdown - vérifie la syntaxe de base
- htm - réutilise HTML
- py - vérifie la syntaxe avec ast.parse
- js - vérifie avec node --check (revient à des heuristiques de parenthèses lorsque Node est indisponible)
- vbs
- bat
- qss

### 3. Système de plugins
- Prend en charge les plugins Node.js (.js/.mjs) (basés sur l'environnement Node.js)
- Les plugins Node.js peuvent ajouter des contrôles GUI, manipuler l'éditeur et appeler des bibliothèques Python externes et des extensions Node.js
- Prend en charge les plugins de style .qss
- Fournit une gestion et une exécution des plugins

### 4. Interface utilisateur
- Thèmes sombre/par défaut personnalisables
- Fonctionnalité de recherche et remplacement
- Paramètres de police
- Liste des fichiers récemment ouverts
- Barre d'état affichant le format du fichier et la position du curseur

### 5. Gestion de la configuration
- Enregistre et restaure la taille de la fenêtre
- Enregistre et restaure les paramètres de police
- Enregistre et restaure la sélection du thème
- Gère les fichiers récemment ouverts

### 6. Prise en charge de la localisation multilingue de l'interface

<details>
<summary>Cliquez pour développer / réduire la liste des langues (92 langues au total)</summary>

1. Chinois simplifié (Chine continentale)
2. Chinois traditionnel (Hong Kong, Chine)
3. Chinois traditionnel (Taïwan, Chine)
4. Chinois classique (Huaxia)
5. Vieil anglais (anglais shakespearien)
6. Anglais (États-Unis)
7. Anglais (Royaume-Uni, moderne)
8. Allemand (Allemagne)
9. Allemand (Autriche)
10. Russe
11. Français
12. Espagnol
13. Japonais
14. Coréen
15. Finnois
16. Polonais
17. Latin
18. Tibétain
19. Arabe
20. Mandchou (translittération)
21. Hmong (Hmong blanc)
22. Zhuang
23. Zoulou
24. Tchèque (République tchèque)
25. Suédois (Suède)
26. Italien (Italie)
27. Portugais (Brésil)
28. Portugais (Portugal)
29. Néerlandais (Pays-Bas)
30. Turc (Turquie)
31. Vietnamien (Vietnam)
32. Hindi (Inde)
33. Bengali (Bangladesh)
34. Thaï (Thaïlande)
35. Indonésien (Indonésie)
36. Malais (Malaisie)
37. Hébreu (Israël)
38. Persan (Iran)
39. Ourdou (Pakistan)
40. Tamoul (Inde)
41. Télougou (Inde)
42. Lao (Laos)
43. Khmer (Cambodge)
44. Birman (Myanmar)
45. Cingalais (Sri Lanka)
46. Népalais (Népal)
47. Pendjabi (Inde)
48. Gujarati (Inde)
49. Kannada (Inde)
50. Malayalam (Inde)
51. Odia (Inde)
52. Assamais (Inde)
53. Bhojpuri (Inde)
54. Sindhi (Inde)
55. Ukrainien (Ukraine)
56. Roumain (Roumanie)
57. Hongrois (Hongrie)
58. Grec (Grèce)
59. Bulgare (Bulgarie)
60. Serbe (Serbie)
61. Croate (Croatie)
62. Slovaque (Slovaquie)
63. Slovène (Slovénie)
64. Lituanien (Lituanie)
65. Letton (Lettonie)
66. Estonien (Estonie)
67. Islandais (Islande)
68. Maltais (Malte)
69. Irlandais (Irlande)
70. Gallois (Royaume-Uni)
71. Gaélique écossais (Royaume-Uni)
72. Cornique (Royaume-Uni)
73. Breton (France)
74. Occitan (France)
75. Corse (France)
76. Allemand suisse (Suisse)
77. Alémanique (Suisse)
78. Romanche (Suisse)
79. Frison (Pays-Bas)
80. Luxembourgeois (Luxembourg)
81. Féroïen (Îles Féroé)
82. Groenlandais (Groenland)
83. Samoan (Samoa)
84. Tongien (Tonga)
85. Māori (Nouvelle-Zélande)
86. Tuvaluan (Tuvalu)
87. Sami d'Inari (Finlande)
88. Sami du Sud
89. Sami du Nord
90. Hawaïen (États-Unis)
91. Cherokee (États-Unis)
92. Chinois Wu (Ningbo)

Remarque : parmi les fichiers de traduction ci-dessus, les grandes langues sont principalement traduites par des humains, tandis que les langues minoritaires utilisent la traduction par IA, avec le modèle : deepseek v4-flash ; les langues humoristiques/parodiques comme le dialecte de Ningbo sont entièrement traduites par des humains.

</details>

### 7. Prise en charge de la vérification grammaticale et orthographique en langage naturel
#### Prend en charge les langues suivantes


| Langue | Dialectes/variantes pris en charge |
| :--- | :--- |
| **Anglais (en)** | Australie (AU), Canada (CA), Royaume-Uni (GB), Nouvelle-Zélande (NZ), Afrique du Sud (ZA), États-Unis (US) |
| **Allemand (de)** | Autriche (AT), Allemagne (DE), Suisse (CH) |
| **Français (fr)** | Belgique (BE), Canada (CA), Suisse (CH) |
| **Portugais (pt)** | Angola (AO), Brésil (BR), Mozambique (MZ), Portugal (PT) |
| **Espagnol (es)** | Prend en charge l'usage du « voseo » |
| **Néerlandais (nl)** | Belgique (BE) |
| **Catalan (ca)** | Baléare (Balearic), Valencien (Valencian) |                                            
---

## Guide de développement de plugins

### Écriture de plugins Node.js

Les plugins Node.js sont écrits en JavaScript et s'exécutent dans un sous-processus `node` séparé. Les plugins se connectent au programme principal via l'objet global `yunmo`, et peuvent :

- Créer et manipuler des **contrôles GUI** (ajoutés au panneau de plugins à droite de la fenêtre principale)
- Lire/écrire le **contenu de l'éditeur** actuel, ainsi que des opérations plus fines sur la sélection/le curseur/les lignes
- Appeler des **bibliothèques Python externes** (numpy, openpyxl, requests, ...)
- Utiliser des **extensions Node.js** (`require` natif : fs, path, http, modules npm, ...)
- Accéder à la **session/configuration**, aux **capacités système** (presse-papiers, variables d'environnement, exécution de commandes, ouverture de fichiers et d'URL), aux **améliorations du système de fichiers** et aux **boîtes de dialogue UI intégrées** (les autorisations correspondantes doivent être déclarées dans l'en-tête du plugin)

#### Environnement des plugins

- Node.js doit être installé et ajouté au PATH.
- Placez les fichiers de plugin dans le dossier `plugins/` du répertoire courant, avec l'extension `.js` ou `.mjs`.
- À l'exécution du plugin, `globalThis.yunmo` est prêt.

#### Modèle d'autorisation (autorisation déclarative)

Les capacités de base (lecture/écriture de l'éditeur, gestion des contrôles, `pyImport`, etc.) sont ouvertes à tous les plugins par défaut. Les **capacités à privilèges élevés** (lecture/écriture de la configuration, presse-papiers, variables d'environnement, exécution de commandes, améliorations du système de fichiers, ouverture de fichiers/URL, boîtes de dialogue UI intégrées) nécessitent que vous déclariez `@permission <nom>` dans l'en-tête du fichier de plugin avant que le processus principal ne les autorise ; les autorisations non déclarées seront refusées et renverront une erreur `missing permission`.

```javascript
/**
 * Exemple de déclaration d'autorisation : commentez simplement les autorisations utilisées en haut du fichier
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| Nom de l'autorisation | API autorisées |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})` (exécuter des commandes externes) |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> Un exemple complet couvrant toutes les nouvelles API et déclarations d'autorisation se trouve dans `src/plugins/example_advanced.js`.

#### Exemple : plugin Node.js de base

```javascript
// hello-world.js
// Utiliser les modules intégrés de Node.js (extensions Node.js)
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // Lire le contenu de l'éditeur
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### Exemple : ajout de contrôles GUI

Les plugins Node.js peuvent ajouter des contrôles au panneau de plugins à droite de la fenêtre principale. Les événements de clic sur les contrôles sont transmis au plugin sous la forme `click_<handle>`.

```javascript
// gui-demo.js
async function main() {
  // Créer une étiquette et un bouton, obtenir les handles des contrôles
  const status = await yunmo.createWidget('QLabel', { text: 'Veuillez sélectionner un fichier' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: 'Saisir le contenu…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: 'Compter les mots' });

  // Placer les contrôles dans le panneau de plugins
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // Écouter les événements de clic sur le bouton (click_<handle>)
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `${words} mots saisis, ${text.length} caractères`);
  });
}
main();
```

> Remarque : `createWidget` renvoie un handle de contrôle ; `click_<handle>` correspond au nom de l'événement de clic du contrôle.

Types de contrôles pris en charge : `QLabel`, `QPushButton`, `QLineEdit`, `QPlainTextEdit`, `QTextEdit`, `QCheckBox`, `QComboBox`, `QSpinBox`, `QListWidget`.

#### Exemple : appel de bibliothèques Python externes

```javascript
// python-demo.js
async function main() {
  // Importer une bibliothèque Python externe (doit être installée)
  const np = await yunmo.pyImport('numpy');

  // Appels de méthodes : await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // Accès aux attributs : await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport` renvoie un **proxy chaîné paresseux** : `await obj.attr` récupère un attribut, `await obj.method(args)` appelle une méthode ; lorsque vous devez passer un objet proxy comme argument à un autre appel Python, passez simplement le proxy directement. Lorsqu'un objet n'est plus nécessaire, vous pouvez libérer le handle avec `yunmo.pyRelease(obj._handle)`.

#### Exemple : nouvelles API et déclarations d'autorisation

Les API à privilèges élevés nécessitent que les autorisations soient déclarées en haut du fichier ; l'exemple suivant montre l'utilisation des nouvelles capacités telles que les améliorations de l'éditeur, la configuration, le presse-papiers et le système de fichiers (voir `src/plugins/example_advanced.js` pour un exemple complet) :

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // Améliorations de l'éditeur (aucune autorisation requise)
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('Texte remplacé');

  // Session / configuration (@permission config)
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // Presse-papiers (@permission clipboard)
  await yunmo.clipboardWrite('Depuis le plugin');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // Système de fichiers (@permission filesystem)
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('Entrées du répertoire du plugin : ' + entries.length);

  // Exécuter des commandes externes / variables d'environnement (nécessite respectivement @permission exec / env)
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### Aperçu de l'API yunmo

**Base (aucune autorisation requise)**

| Méthode | Description |
| --- | --- |
| `log(...args)` | Afficher des journaux |
| `getEditorText()` / `setEditorText(text)` | Lire/écrire le contenu de l'éditeur |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | Opérations sur la sélection |
| `getCursorPosition()` / `setCursorPosition(block, column)` | Obtenir/positionner le curseur (block commence à 0) |
| `getBlockCount()` | Nombre total de lignes (blocs) du document |
| `getLineText(line)` | Lire le contenu d'une ligne spécifiée |
| `getEditorPath()` | Chemin du fichier actuel |
| `getCharacterCount()` | Nombre total de caractères du document |
| `getSelection()` / `setSelection(start, end)` | Lire/définir la sélection ({start, end, text}) |
| `insertTextAt(position, text)` | Insérer du texte à une position donnée du document |
| `getDocumentModified()` / `setDocumentModified(bool)` | Lire/définir l'indicateur « non enregistré » du document |
| `createWidget(type, props)` | Créer un contrôle, renvoie un handle (props prend en charge text / placeholder / checked) |
| `setText(handle, text)` / `getText(handle)` | Lire/définir le texte du contrôle |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | Définir/lire les propriétés du contrôle (enabled / visible / tooltip, etc.) |
| `setWidgetItems(handle, items)` | Définir les éléments de QComboBox / QListWidget |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | Lire/définir l'index sélectionné actuel |
| `getCurrentItemText(handle)` | Lire le texte de l'élément sélectionné actuel |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | Lire/définir l'état coché de QCheckBox |
| `addToLayout(handle, index?)` | Ajouter un contrôle au panneau de plugins |
| `clearPluginPanel()` | Vider les contrôles du panneau de plugins |
| `on(name, handler)` / `off(name, handler?)` | Écouter/supprimer des événements du processus principal (tels que clic de contrôle `click_<handle>`, bascule `switch_<handle>`, changement de texte `change_<handle>`, case à cocher `toggled_<handle>`) |
| `showMessage(level, title, text)` | Afficher une boîte de message (level: info / warning / question / critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | Lire/définir le titre de la fenêtre principale |
| `getSystemInfo()` | Obtenir les informations sur l'environnement système / Python / Node |
| `getPluginInfo()` | Obtenir le chemin, le nom et autres métadonnées du plugin actuel |
| `getLanguage()` | Obtenir le code de langue de l'interface actuelle |
| `getCurrentFileFormat()` | Format du document actuel (json / md / html ...) |
| `getAppTitle()` | Titre de la fenêtre principale |
| `readFile(path)` / `writeFile(path, content)` | Lire/écrire des fichiers via le processus principal (multiplateforme) |
| `pyImport(moduleName)` | Importer une bibliothèque Python externe, renvoie un objet proxy |
| `pyCall(handle, args)` | Appeler un objet Python importé, renvoie une valeur brute ou un proxy d'objet |
| `pyExecute(code)` | Exécuter du code Python arbitraire, renvoie `repr` |
| `pyRelease(handle)` | Libérer un handle d'objet Python inutilisé (récupérer la mémoire) |
| `finish(result)` | Terminer le plugin et renvoyer un résultat |

**Nécessite des autorisations déclarées (voir le modèle d'autorisation ci-dessus)**

| Méthode | Autorisation requise | Description |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | Lire/écrire la configuration de l'application (renvoie tout si key est omis) |
| `getRecentFiles()` | `config` | Liste des fichiers récemment ouverts |
| `clipboardRead()` | `clipboard` | Lire le presse-papiers système |
| `clipboardWrite(text)` | `clipboard` | Écrire dans le presse-papiers système |
| `getEnv(name?)` | `env` | Lire les variables d'environnement (renvoie tout si name est omis) |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | Exécuter une commande externe, renvoie `{code, stdout, stderr}` |
| `listDir(path)` | `filesystem` | Lister un répertoire, renvoie un tableau d'entrées (avec is_dir / size) |
| `pathExists(path)` | `filesystem` | Vérifier si un chemin existe |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | Lecture/écriture binaire (base64) |
| `appendFile(path, content)` | `filesystem` | Ajouter du texte |
| `moveFile(src, dst)` | `filesystem` | Déplacer/renommer |
| `removeFile(path)` | `filesystem` | Supprimer un fichier ou un répertoire |
| `openUrl(url)` | `open` | Ouvrir une URL avec le navigateur par défaut du système |
| `openFile({path, app?})` | `open` | Ouvrir un fichier avec le programme par défaut du système (ou une application spécifiée) |
| `openFileDialog({title?, dir?, filter?})` | `ui` | Boîte de dialogue d'ouverture de fichier, renvoie le chemin (chaîne vide en cas d'annulation) |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | Boîte de dialogue d'enregistrement de fichier, renvoie le chemin |
| `inputDialog({title?, label?, default?})` | `ui` | Boîte de dialogue de saisie, renvoie `{ok, text}` |
| `showStatusMessage(text, timeout?)` | `ui` | Afficher un message temporaire dans la barre d'état inférieure |
| `showAlert({level, title, text})` | `ui` | Afficher une boîte de message (level: info / warning / critical / question) |

> Lorsqu'une autorisation n'est pas déclarée, les méthodes protégées ci-dessus rejetteront la Promise, et le message d'erreur contiendra `missing permission`.

#### Installation et utilisation des plugins

1. **Placer les fichiers de plugin** : Placez les fichiers de plugin (.js/.mjs) dans le dossier `plugins/` du répertoire courant
2. **Charger dans l'application** :
   - Ouvrir Yunmo Note
   - Sélectionner « Plugin » → « Charger un plugin » dans la barre de menus
   - Sélectionner votre fichier de plugin
3. **Exécuter le plugin** :
   - Sélectionner « Plugin » → « Exécuter un plugin » dans la barre de menus
   - Sélectionner le plugin à exécuter dans la boîte de dialogue qui apparaît
4. **Gérer les plugins** :
   - Sélectionner « Plugin » → « Gestion des plugins » dans la barre de menus
   - Vous pouvez afficher, actualiser et supprimer les plugins installés

> Yunmo Note a abandonné la prise en charge des plugins batch `.bat` et des plugins VBScript `.vbs`, et ne conserve que les plugins Node.js (.js/.mjs) et les plugins de style .qss.

#### Notes de sécurité des plugins

1. **N'exécutez que des plugins de confiance** : les plugins peuvent accéder à votre système de fichiers et à votre réseau
2. **Inspectez le code source** : inspectez toujours le code source du plugin avant de l'exécuter
3. **Contrôle des autorisations** : les plugins n'obtiennent les capacités à privilèges élevés correspondantes (`config` / `exec` / `filesystem` / `clipboard`, etc.) qu'après les avoir déclarées dans l'en-tête du fichier ; les capacités de base sont ouvertes par défaut. Avant d'installer des plugins de sources inconnues, veuillez confirmer que leurs déclarations `@permission` correspondent à vos attentes. Malgré l'autorisation déclarative, les plugins s'exécutent toujours avec les privilèges système de l'utilisateur exécutant le programme. N'exécutez pas de plugins de provenance inconnue !!!
4. **Limitations du bac à sable** : certains systèmes peuvent imposer des restrictions de sécurité supplémentaires à l'exécution de scripts

---

## Remerciements

- Merci à [Alibaba Iconfont](https://www.iconfont.cn) pour la fourniture de ressources d'icônes gratuites
- Merci à [Lanzou Cloud](https://lanzou.com) pour la fourniture de services de stockage de fichiers gratuits
- Merci à tous les sponsors
- Merci à tous les testeurs et utilisateurs ayant fourni des retours
##### Liste de remerciements des sponsors
###### Aucun pour le moment

---

## Faire un don
 Si vous trouvez Yunmo Note utile, vous êtes invité à [faire un don](https://afdian.com/a/hotsmp) pour soutenir le développement.
 Par ailleurs, si vous avez des suggestions ou des commentaires, vous pouvez également me contacter via [l'e-mail personnel de l'auteur](mailto:liuchimo@outlook.com)

---

## Licence
###### Apache License 2.0

---

## Mentions légales et conditions d'utilisation (T&C)
#### Vous devez lire cette section avant d'utiliser le logiciel binaire de ce projet ou de distribuer le code source du projet.

1. Ce projet est sous licence Apache License 2.0. Vous devriez avoir reçu une copie de la Apache License 2.0 avec ce projet ; sinon, veuillez consulter [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)
2. Lorsque vous utilisez, copiez, modifiez ou distribuez ce projet sous quelque forme que ce soit (y compris le code source et le code objet), vous devez respecter les termes de la Apache License 2.0.
3. Tout litige découlant de ou lié à ce projet doit être résolu par une négociation amiable entre les parties ; si aucun accord n'est trouvé dans les trente jours à compter de la date à laquelle une partie notifie par écrit l'autre partie, l'une ou l'autre partie peut intenter une action devant le tribunal populaire compétent du lieu de résidence habituelle du principal mainteneur actuel de ce projet.
4. La conclusion, la validité, l'interprétation, l'exécution et le règlement des litiges du présent document sont régis par le droit de la région continentale de la République populaire de Chine (à l'exclusion du droit de Hong Kong, Macao et Taïwan).


###### Copyright © LCM_MC 2026. Tous droits non expressément accordés sont réservés.
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
