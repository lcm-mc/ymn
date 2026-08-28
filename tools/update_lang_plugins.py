# -*- coding: utf-8 -*-
"""
Copyright (C) LCM_MC(https://github.com/lcm-mc/ https://gitee.com/liu-chimo/ https://github.com/LCMLCMLCMLCMM/) 2022-2026

This program is free software. You can redistribute it and/or modify it
under the terms of the WTFPL (Do What The Fuck You Want To Public License),
Version 2, as published by Sam Hocevar. See http://www.wtfpl.net/ for details.
"""

"""
更新所有 .json 语言文件中与插件系统相关的文案：

- 取消对 .bat / .vbs 的支持：删除 batch / vbscript / plugin_cscript_not_found 键。
- plugin_files 过滤器改为只含 .js/.mjs/.qss。
- 新增 qt_style 过滤器键（配合 main.py 使用）。
- 更新 plugin_help 为 Node.js 插件说明（按语言本地化）。

用法： python tools/update_lang_plugins.py
"""

import glob
import json
import os

LANG_DIR = os.path.join(os.path.dirname(__file__), '..', 'src', 'Lang')

# 各语言的新 plugin_help 文案（\n 表示换行）。
PLUGIN_HELP = {
    'zh-CN': (
        "云墨笔记插件系统说明：\n"
        "\n"
        "支持的插件类型：\n"
        "- Node.js (.js/.mjs) - 需要 Node.js 环境，可添加 GUI 控件、调用外部 Python 库与 Node.js 扩展\n"
        "- 样式包 (.qss) - Qt 样式\n"
        "\n"
        "插件目录：当前目录下的 plugins/ 文件夹\n"
        "\n"
        "安全说明：\n"
        "- 仅执行您信任的插件\n"
        "- 插件可能访问您的文件系统和网络\n"
        "- 建议在执行前检查插件源码\n"
        "\n"
        "开发说明：\n"
        "- 使用 JavaScript 编写插件，可访问全局对象 yunmo\n"
        "- 可读取/写入编辑器内容，创建控件，调用外部 Python 库\n"
        "- 需要帮助请前往 README.MD"
    ),
    'zh-TW': (
        "雲墨筆記外掛程式系統說明：\n"
        "\n"
        "支援的外掛程式類型：\n"
        "- Node.js (.js/.mjs) - 需要 Node.js 環境，可新增 GUI 控制項、呼叫外部 Python 程式庫與 Node.js 擴充\n"
        "- 樣式包 (.qss) - Qt 樣式\n"
        "\n"
        "外掛程式目錄：目前目錄下的 plugins/ 資料夾\n"
        "\n"
        "安全說明：\n"
        "- 僅執行您信任的外掛程式\n"
        "- 外掛程式可能存取您的檔案系統和網路\n"
        "- 建議在執行前檢查外掛程式原始碼\n"
        "\n"
        "開發說明：\n"
        "- 使用 JavaScript 編寫外掛程式，可存取全域物件 yunmo\n"
        "- 可讀取/寫入編輯器內容、建立控制項、呼叫外部 Python 程式庫\n"
        "- 需要幫助請前往 README.MD"
    ),
    'zh-HK': (
        "雲墨筆記外掛程式系統說明：\n"
        "\n"
        "支援嘅外掛程式類型：\n"
        "- Node.js (.js/.mjs) - 需要 Node.js 環境，可以加 GUI 控制項、呼叫外部 Python 庫同 Node.js 擴充\n"
        "- 樣式包 (.qss) - Qt 樣式\n"
        "\n"
        "外掛程式目錄：當前目錄下嘅 plugins/ 資料夾\n"
        "\n"
        "安全說明：\n"
        "- 只執行你信任嘅外掛程式\n"
        "- 外掛程式可能存取你嘅檔案系統同網絡\n"
        "- 建議喺執行前檢查外掛程式原始碼\n"
        "\n"
        "開發說明：\n"
        "- 用 JavaScript 編寫外掛程式，可以存取全域物件 yunmo\n"
        "- 可以讀取/寫入編輯器內容、建立控制項、呼叫外部 Python 庫\n"
        "- 需要幫助請前往 README.MD"
    ),
    'zh-Classical': (
        "雲墨劄記插件系統說明：\n"
        "\n"
        "支援之插件類型：\n"
        "- Node.js (.js/.mjs) - 需 Node.js 環境，可添 GUI 控件、召外置 Python 庫與 Node.js 擴張\n"
        "- 樣式包 (.qss) - Qt 樣式\n"
        "\n"
        "插件目錄：當前目錄下之 plugins/ 資料夾\n"
        "\n"
        "安全說明：\n"
        "- 僅執行汝信任之插件\n"
        "- 插件可能存取汝之卷帙系統同網路\n"
        "- 建議於執行前檢查插件原始碼\n"
        "\n"
        "開發說明：\n"
        "- 用 JavaScript 編寫插件，可存取全域物件 yunmo\n"
        "- 可讀寫編輯器內容、建控件、召外置 Python 庫\n"
        "- 需助可往 README.MD"
    ),
    'en-US': (
        "Yunmo Note Plugin System:\n"
        "\n"
        "Supported plugin types:\n"
        "- Node.js (.js/.mjs) - Requires Node.js; can add GUI widgets, call external Python libraries and Node.js extensions\n"
        "- Style pack (.qss) - Qt styles\n"
        "\n"
        "Plugin Directory: plugins/ folder in the current directory\n"
        "\n"
        "Security Notes:\n"
        "- Only execute plugins you trust\n"
        "- Plugins may access your file system and network\n"
        "- It is recommended to inspect plugin source code before execution\n"
        "\n"
        "Development Notes:\n"
        "- Write plugins in JavaScript; the global object yunmo is available\n"
        "- Read/write editor content, create widgets, call external Python libraries\n"
        "- See README.MD for details"
    ),
    'en-UK': (
        "Yunmo Note Plugin System:\n"
        "\n"
        "Supported plugin types:\n"
        "- Node.js (.js/.mjs) - Requires Node.js; can add GUI widgets, call external Python libraries and Node.js extensions\n"
        "- Style pack (.qss) - Qt styles\n"
        "\n"
        "Plugin Directory: plugins/ folder in the current directory\n"
        "\n"
        "Security Notes:\n"
        "- Only execute plugins you trust\n"
        "- Plugins may access your file system and network\n"
        "- It is recommended to inspect plugin source code before execution\n"
        "\n"
        "Development Notes:\n"
        "- Write plugins in JavaScript; the global object yunmo is available\n"
        "- Read/write editor content, create widgets, call external Python libraries\n"
        "- See README.MD for details"
    ),
    'en-Classical': (
        "Yunmo Note Plugin System:\n"
        "\n"
        "Supported plugin types:\n"
        "- Node.js (.js/.mjs) - Requireth Node.js; canst add GUI widgets, call external Python libraries and Node.js extensions\n"
        "- Style pack (.qss) - Qt styles\n"
        "\n"
        "Plugin Directory: plugins/ folder in the current directory\n"
        "\n"
        "Security Notes:\n"
        "- Execute only plugins thou trusteth\n"
        "- Plugins may access thy file system and network\n"
        "- 'Tis recommended to inspect plugin source code before execution\n"
        "\n"
        "Development Notes:\n"
        "- Write plugins in JavaScript; the global object yunmo is available\n"
        "- Read/write editor content, create widgets, call external Python libraries\n"
        "- See README.MD for details"
    ),
    'de-DE': (
        "Yunmo Note Plugin-System:\n"
        "\n"
        "Unterstützte Plugin-Typen:\n"
        "- Node.js (.js/.mjs) - Erfordert Node.js; kann GUI-Widgets hinzufügen, externe Python-Bibliotheken und Node.js-Erweiterungen aufrufen\n"
        "- Stil-Paket (.qss) - Qt-Stile\n"
        "\n"
        "Plugin-Verzeichnis: plugins/ Ordner im aktuellen Verzeichnis\n"
        "\n"
        "Sicherheitshinweise:\n"
        "- Führen Sie nur Plugins aus, denen Sie vertrauen\n"
        "- Plugins können auf Ihr Dateisystem und Netzwerk zugreifen\n"
        "- Es wird empfohlen, den Plugin-Quellcode vor der Ausführung zu überprüfen\n"
        "\n"
        "Entwicklungshinweise:\n"
        "- Schreiben Sie Plugins in JavaScript; das globale Objekt yunmo ist verfügbar\n"
        "- Editor-Inhalte lesen/schreiben, Widgets erstellen, externe Python-Bibliotheken aufrufen\n"
        "- Einzelheiten finden Sie in README.MD"
    ),
    'de-AT': (
        "Yunmo Note Plugin-System:\n"
        "\n"
        "Unterstützte Plugin-Typen:\n"
        "- Node.js (.js/.mjs) - Erfordert Node.js; kann GUI-Widgets hinzufügen, externe Python-Bibliotheken und Node.js-Erweiterungen aufrufen\n"
        "- Stil-Paket (.qss) - Qt-Stile\n"
        "\n"
        "Plugin-Verzeichnis: plugins/ Ordner im aktuellen Verzeichnis\n"
        "\n"
        "Sicherheitshinweise:\n"
        "- Führen Sie nur Plugins aus, denen Sie vertrauen\n"
        "- Plugins können auf Ihr Dateisystem und Netzwerk zugreifen\n"
        "- Es wird empfohlen, den Plugin-Quellcode vor der Ausführung zu überprüfen\n"
        "\n"
        "Entwicklungshinweise:\n"
        "- Schreiben Sie Plugins in JavaScript; das globale Objekt yunmo ist verfügbar\n"
        "- Editor-Inhalte lesen/schreiben, Widgets erstellen, externe Python-Bibliotheken aufrufen\n"
        "- Einzelheiten finden Sie in README.MD"
    ),
    'fr-FR': (
        "Système de plugins Yunmo Note :\n"
        "\n"
        "Types de plugins pris en charge :\n"
        "- Node.js (.js/.mjs) - Nécessite Node.js ; peut ajouter des widgets GUI, appeler des bibliothèques Python externes et des extensions Node.js\n"
        "- Pack de styles (.qss) - Styles Qt\n"
        "\n"
        "Répertoire des plugins : dossier plugins/ dans le répertoire actuel\n"
        "\n"
        "Notes de sécurité :\n"
        "- N'exécutez que des plugins de confiance\n"
        "- Les plugins peuvent accéder à votre système de fichiers et réseau\n"
        "- Il est recommandé d'inspecter le code source du plugin avant exécution\n"
        "\n"
        "Notes de développement :\n"
        "- Écrivez des plugins en JavaScript ; l'objet global yunmo est disponible\n"
        "- Lire/écrire le contenu de l'éditeur, créer des widgets, appeler des bibliothèques Python externes\n"
        "- Voir README.MD pour plus de détails"
    ),
    'es-ES': (
        "Sistema de complementos de Yunmo Note:\n"
        "\n"
        "Tipos de complementos admitidos:\n"
        "- Node.js (.js/.mjs) - Requiere Node.js; puede añadir widgets de GUI, llamar bibliotecas Python externas y extensiones Node.js\n"
        "- Paquete de estilos (.qss) - Estilos Qt\n"
        "\n"
        "Directorio de complementos: carpeta plugins/ en el directorio actual\n"
        "\n"
        "Notas de seguridad:\n"
        "- Ejecute solo complementos de confianza\n"
        "- Los complementos pueden acceder a su sistema de archivos y red\n"
        "- Se recomienda inspeccionar el código fuente del complemento antes de ejecutarlo\n"
        "\n"
        "Notas de desarrollo:\n"
        "- Escriba complementos en JavaScript; el objeto global yunmo está disponible\n"
        "- Leer/escribir contenido del editor, crear widgets, llamar bibliotecas Python externas\n"
        "- Consulte README.MD para más detalles"
    ),
    'ru-RU': (
        "Система плагинов Yunmo Note:\n"
        "\n"
        "Поддерживаемые типы плагинов:\n"
        "- Node.js (.js/.mjs) - Требуется Node.js; можно добавлять виджеты GUI, вызывать внешние библиотеки Python и расширения Node.js\n"
        "- Пакет стилей (.qss) - Стили Qt\n"
        "\n"
        "Каталог плагинов: папка plugins/ в текущем каталоге\n"
        "\n"
        "Примечания по безопасности:\n"
        "- Выполняйте только доверенные плагины\n"
        "- Плагины могут получать доступ к вашей файловой системе и сети\n"
        "- Рекомендуется проверять исходный код плагина перед выполнением\n"
        "\n"
        "Примечания по разработке:\n"
        "- Пишите плагины на JavaScript; доступен глобальный объект yunmo\n"
        "- Читать/записывать содержимое редактора, создавать виджеты, вызывать внешние библиотеки Python\n"
        "- Подробнее см. README.MD"
    ),
    'ja-JP': (
        "Yunmo Note プラグインシステム:\n"
        "\n"
        "サポートされているプラグインタイプ:\n"
        "- Node.js (.js/.mjs) - Node.js が必要。GUIウィジェットの追加、外部PythonライブラリやNode.js拡張の呼び出しが可能\n"
        "- スタイルパック (.qss) - Qt スタイル\n"
        "\n"
        "プラグインディレクトリ：現在のディレクトリの plugins/ フォルダ\n"
        "\n"
        "セキュリティに関する注意:\n"
        "- 信頼できるプラグインのみを実行してください\n"
        "- プラグインはファイルシステムやネットワークにアクセスする可能性があります\n"
        "- 実行前にプラグインのソースコードを確認することを推奨します\n"
        "\n"
        "開発に関する注意:\n"
        "- JavaScript でプラグインを記述。グローバルオブジェクト yunmo が利用可能\n"
        "- エディタ内容の読み書き、ウィジェット作成、外部Pythonライブラリの呼び出し\n"
        "- 詳細は README.MD を参照"
    ),
    'ko-KR': (
        "Yunmo Note 플러그인 시스템:\n"
        "\n"
        "지원되는 플러그인 유형:\n"
        "- Node.js (.js/.mjs) - Node.js 필요. GUI 위젯 추가, 외부 Python 라이브러리 및 Node.js 확장 호출 가능\n"
        "- 스타일 팩 (.qss) - Qt 스타일\n"
        "\n"
        "플러그인 디렉터리: 현재 디렉터리의 plugins/ 폴더\n"
        "\n"
        "보안 참고 사항:\n"
        "- 신뢰하는 플러그인만 실행하십시오\n"
        "- 플러그인은 파일 시스템 및 네트워크에 액세스할 수 있습니다\n"
        "- 실행 전에 플러그인 소스 코드를 검사하는 것이 좋습니다\n"
        "\n"
        "개발 참고 사항:\n"
        "- JavaScript로 플러그인을 작성하세요. 전역 객체 yunmo 사용 가능\n"
        "- 편집기 내용 읽기/쓰기, 위젯 생성, 외부 Python 라이브러리 호출\n"
        "- 자세한 내용은 README.MD 참조"
    ),
    'fi-FI': (
        "Yunmo Note -liitännäisjärjestelmä:\n"
        "\n"
        "Tuetut liitännäistyypit:\n"
        "- Node.js (.js/.mjs) - Vaatii Node.js; lisää GUI-widgetejä, kutsuu ulkoisia Python-kirjastoja ja Node.js-laajennuksia\n"
        "- Tyylipaketti (.qss) - Qt-tyylit\n"
        "\n"
        "Liitännäisten hakemisto: plugins/-kansio nykyisessä hakemistossa\n"
        "\n"
        "Turvallisuusohjeet:\n"
        "- Suorita vain luotettavia liitännäisiä\n"
        "- Liitännäiset voivat käyttää tiedostojärjestelmääsi ja verkkoasi\n"
        "- On suositeltavaa tarkistaa liitännäisen lähdekoodi ennen suorittamista\n"
        "\n"
        "Kehitysohjeet:\n"
        "- Kirjoita liitännäisiä JavaScriptillä; globaali objekti yunmo on käytettävissä\n"
        "- Lue/kirjoita editorin sisältöä, luo widgetejä, kutsu ulkoisia Python-kirjastoja\n"
        "- Katso README.MD"
    ),
    'pl-PL': (
        "System wtyczek Yunmo Note:\n"
        "\n"
        "Obsługiwane typy wtyczek:\n"
        "- Node.js (.js/.mjs) - Wymaga Node.js; dodaje widżety GUI, wywołuje zewnętrzne biblioteki Python i rozszerzenia Node.js\n"
        "- Pakiet stylów (.qss) - Style Qt\n"
        "\n"
        "Katalog wtyczek: folder plugins/ w bieżącym katalogu\n"
        "\n"
        "Wskazówki dotyczące bezpieczeństwa:\n"
        "- Uruchamiaj tylko zaufane wtyczki\n"
        "- Wtyczki mogą uzyskiwać dostęp do systemu plików i sieci\n"
        "- Zaleca się sprawdzenie kodu źródłowego wtyczki przed uruchomieniem\n"
        "\n"
        "Wskazówki dotyczące programowania:\n"
        "- Pisz wtyczki w JavaScript; dostępny jest globalny obiekt yunmo\n"
        "- Czytaj/zapisuj zawartość edytora, twórz widżety, wywołuj zewnętrzne biblioteki Python\n"
        "- Szczegóły w README.MD"
    ),
}

# plugin_files（含各语言已有开头文案，仅替换扩展名）
PLUGIN_FILES_PREFIX = {
    'zh-CN': '插件文件', 'zh-TW': '外掛程式檔案', 'zh-HK': '外掛程式檔案', 'zh-Classical': '插件卷帙',
    'en-US': 'Plugin Files', 'en-UK': 'Plugin Files', 'en-Classical': 'Plugin Files',
    'de-DE': 'Plugin-Dateien', 'de-AT': 'Plugin-Dateien', 'fr-FR': 'Fichiers plugin',
    'es-ES': 'Archivos de complemento', 'ru-RU': 'Файлы плагинов', 'ja-JP': 'プラグインファイル',
    'ko-KR': '플러그인 파일', 'fi-FI': 'Liitännäistiedostot', 'pl-PL': 'Pliki wtyczek',
}

# qt_style 过滤器文案
QT_STYLE = {
    'zh-CN': 'Qt 样式文件 (*.qss)', 'zh-TW': 'Qt 樣式檔 (*.qss)', 'zh-HK': 'Qt 樣式檔 (*.qss)',
    'zh-Classical': 'Qt 樣式卷帙 (*.qss)', 'en-US': 'Qt Style Files (*.qss)', 'en-UK': 'Qt Style Files (*.qss)', 'en-Classical': 'Qt Style Files (*.qss)',
    'de-DE': 'Qt-Stildateien (*.qss)', 'de-AT': 'Qt-Stildateien (*.qss)', 'fr-FR': 'Fichiers de style Qt (*.qss)',
    'es-ES': 'Archivos de estilo Qt (*.qss)', 'ru-RU': 'Файлы стилей Qt (*.qss)',
    'ja-JP': 'Qt スタイルファイル (*.qss)', 'ko-KR': 'Qt 스타일 파일 (*.qss)',
    'fi-FI': 'Qt-tyylitiedostot (*.qss)', 'pl-PL': 'Pliki stylów Qt (*.qss)',
}


def lang_key(lang_code):
    return lang_code


def main():
    files = sorted(glob.glob(os.path.join(LANG_DIR, '*.json')))
    for f in files:
        code = os.path.splitext(os.path.basename(f))[0]
        with open(f, encoding='utf-8') as fh:
            data = json.load(fh)

        changed = False

        ff = data.get('file_filters', {})
        # 1) plugin_files
        prefix = PLUGIN_FILES_PREFIX.get(code, 'Plugin Files')
        ff['plugin_files'] = '%s (*.js *.mjs *.qss)' % prefix
        # 2) javascript 增加 .mjs
        js = ff.get('javascript', 'JavaScript 文件 (*.js)')
        js = js.replace('(*.js)', '(*.js *.mjs)')
        ff['javascript'] = js
        # 3) 新增 qt_style
        ff['qt_style'] = QT_STYLE.get(code, 'Qt Style Files (*.qss)')
        # 4) 删除 batch / vbscript
        ff.pop('batch', None)
        ff.pop('vbscript', None)
        changed = True

        msg = data.get('messages', {})
        # 5) 删除 cscript
        if msg.pop('plugin_cscript_not_found', None) is not None:
            changed = True
        # 6) 更新 plugin_help
        new_help = PLUGIN_HELP.get(code)
        if new_help is not None:
            msg['plugin_help'] = new_help
            changed = True

        if changed:
            with open(f, 'w', encoding='utf-8') as fh:
                json.dump(data, fh, ensure_ascii=False, indent=4)
                fh.write('\n')
            print('updated', os.path.basename(f))
        else:
            print('no change', os.path.basename(f))


if __name__ == '__main__':
    main()
