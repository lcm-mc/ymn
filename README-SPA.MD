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
