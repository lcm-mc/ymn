# Yunmo Note - Python으로 구현된 텍스트 편집기

[中文(简体)](README.MD) | [中文(繁體)](README-CHI.MD) | [English](README-ENG.MD) | [Deutsch](README-GER.MD) | [français](README-FRA.MD) | [italiano](README-ITA.MD) | [日本語](README-JAP.MD) | [русский язык](README-RUS.MD) | [español](README-SPA.MD) | [Português](README-POR.MD) | **한국어**

---

**이 버전은 원본 Yunmo Note를 리팩터링한 것입니다**

## 의존성:
#### 구문 검사 기능을 사용하려면 Java 21 호환 버전이 필요하고, 플러그인 기능을 사용하려면 Node.js v24.19.0 호환 버전이 필요하며, Python 서드파티 라이브러리에 의존하는 플러그인을 설치하려면 Python 3.14.0 호환 버전이 필요합니다.
#### 위 버전은 검증된 의존성 버전이며, 다른 버전의 안정성은 보장되지 않습니다.

## 기능

### 1. 구문 강조 지원
다음 파일 형식의 구문 강조를 지원합니다:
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
- 배치 (bat/cmd)
- Language Tool에서 지원하는 모든 언어의 맞춤법 검사 (맞춤법 오류의 빨간 물결 밑줄 표시 포함)


### 2. 구문 검사 기능 (다양한 라이브러리를 사용하지만 대부분 tree-sitter)
다음 형식에 대해 구문 검사를 제공합니다:
- JSON - 구문 유효성 검사
- YAML - 구문 유효성 검사
- XML - 태그 일치 검사
- HTML - 태그 일치 검사
- CSS - 구문 유효성 검사
- INI - 섹션 및 키-값 쌍 형식 검사
- Markdown - 기본 구문 검사
- htm - HTML 재사용
- py - ast.parse로 구문 검사
- js - node --check로 검사 (Node가 없으면 괄호 휴리스틱으로 대체)
- vbs
- bat
- qss

### 3. 플러그인 시스템
- Node.js (.js/.mjs) 플러그인 지원 (Node.js 환경 기반)
- Node.js 플러그인은 GUI 컨트롤 추가, 편집기 조작, 외부 Python 라이브러리 및 Node.js 확장 호출 가능
- .qss 스타일 플러그인 지원
- 플러그인 관리 및 실행 기능 제공

### 4. 사용자 인터페이스
- 사용자 정의 다크/기본 테마
- 찾기 및 바꾸기 기능
- 글꼴 설정
- 최근에 연 파일 목록
- 상태 표시줄에 파일 형식 및 커서 위치 표시

### 5. 구성 관리
- 창 크기 저장 및 복원
- 글꼴 설정 저장 및 복원
- 테마 선택 저장 및 복원
- 최근에 연 파일 관리

### 6. 다국어 UI 현지화 지원

<details>
<summary>언어 목록 펼치기 / 접기 (총 92개 언어)</summary>

1. 중국어 간체 (중국 본토)
2. 중국어 번체 (중국 홍콩)
3. 중국어 번체 (중국 대만)
4. 문어 (화하)
5. 고대 영어 (셰익스피어 영어)
6. 영어 (미국)
7. 영어 (영국, 현대)
8. 독일어 (독일)
9. 독일어 (오스트리아)
10. 러시아어
11. 프랑스어
12. 스페인어
13. 일본어
14. 한국어
15. 핀란드어
16. 폴란드어
17. 라틴어
18. 티베트어
19. 아랍어
20. 만주어 (전사)
21. 몽어 (백몽)
22. 좡어
23. 줄루어
24. 체코어 (체코)
25. 스웨덴어 (스웨덴)
26. 이탈리아어 (이탈리아)
27. 포르투갈어 (브라질)
28. 포르투갈어 (포르투갈)
29. 네덜란드어 (네덜란드)
30. 터키어 (튀르키예)
31. 베트남어 (베트남)
32. 힌디어 (인도)
33. 벵골어 (방글라데시)
34. 태국어 (태국)
35. 인도네시아어 (인도네시아)
36. 말레이어 (말레이시아)
37. 히브리어 (이스라엘)
38. 페르시아어 (이란)
39. 우르두어 (파키스탄)
40. 타밀어 (인도)
41. 텔루구어 (인도)
42. 라오어 (라오스)
43. 크메르어 (캄보디아)
44. 버마어 (미얀마)
45. 싱할라어 (스리랑카)
46. 네팔어 (네팔)
47. 펀자브어 (인도)
48. 구자라트어 (인도)
49. 칸나다어 (인도)
50. 말라얄람어 (인도)
51. 오리야어 (인도)
52. 아삼어 (인도)
53. 보지푸리어 (인도)
54. 신드어 (인도)
55. 우크라이나어 (우크라이나)
56. 루마니아어 (루마니아)
57. 헝가리어 (헝가리)
58. 그리스어 (그리스)
59. 불가리아어 (불가리아)
60. 세르비아어 (세르비아)
61. 크로아티아어 (크로아티아)
62. 슬로바키아어 (슬로바키아)
63. 슬로베니아어 (슬로베니아)
64. 리투아니아어 (리투아니아)
65. 라트비아어 (라트비아)
66. 에스토니아어 (에스토니아)
67. 아이슬란드어 (아이슬란드)
68. 몰타어 (몰타)
69. 아일랜드어 (아일랜드)
70. 웨일스어 (영국)
71. 스코틀랜드 게일어 (영국)
72. 콘월어 (영국)
73. 브르타뉴어 (프랑스)
74. 오크어 (프랑스)
75. 코르시카어 (프랑스)
76. 스위스 독일어 (스위스)
77. 알레만어 (스위스)
78. 로만슈어 (스위스)
79. 프리슬란트어 (네덜란드)
80. 룩셈부르크어 (룩셈부르크)
81. 페로어 (페로 제도)
82. 그린란드어 (그린란드)
83. 사모아어 (사모아)
84. 통가어 (통가)
85. 마오리어 (뉴질랜드)
86. 투발루어 (투발루)
87. 이나리 사미어 (핀란드)
88. 남부 사미어
89. 북부 사미어
90. 하와이어 (미국)
91. 체로키어 (미국)
92. 우어 (닝보)

참고: 위 번역 파일 중 대중 언어는 대부분 수동 번역이며, 소수 언어는 인공지능 번역을 사용합니다. 사용 모델: deepseek v4-flash. 닝보 방언 등 장난/재미 언어는 순수 수동 번역입니다.

</details>

### 7. 자연어 문법 및 맞춤법 검사 지원
#### 다음 언어를 지원합니다


| 언어 | 지원되는 방언/변형 |
| :--- | :--- |
| **영어 (en)** | 호주 (AU), 캐나다 (CA), 영국 (GB), 뉴질랜드 (NZ), 남아프리카 (ZA), 미국 (US) |
| **독일어 (de)** | 오스트리아 (AT), 독일 (DE), 스위스 (CH) |
| **프랑스어 (fr)** | 벨기에 (BE), 캐나다 (CA), 스위스 (CH) |
| **포르투갈어 (pt)** | 앙골라 (AO), 브라질 (BR), 모잠비크 (MZ), 포르투갈 (PT) |
| **스페인어 (es)** | "voseo" 용법 지원 |
| **네덜란드어 (nl)** | 벨기에 (BE) |
| **카탈루냐어 (ca)** | 발레아레스 (Balearic), 발렌시아 (Valencian) |

---

## 플러그인 개발 가이드

### Node.js 플러그인 작성

Node.js 플러그인은 JavaScript로 작성되며 별도의 `node` 하위 프로세스에서 실행됩니다. 플러그인은 전역 객체 `yunmo`를 통해 메인 프로그램과 브리지되며 다음을 수행할 수 있습니다:

- **GUI 컨트롤** 생성 및 조작 (메인 창 오른쪽의 플러그인 패널에 추가됨)
- 현재 **편집기 내용** 읽기/쓰기 및 더 세밀한 선택/커서/줄 작업
- **외부 Python 라이브러리** 호출 (numpy, openpyxl, requests 등)
- **Node.js 확장** 사용 (네이티브 `require`: fs, path, http, npm 모듈 등)
- **세션/구성**, **시스템 기능** (클립보드, 환경 변수, 명령 실행, 파일 및 URL 열기), **파일 시스템 향상** 및 **통합 UI 대화 상자** 액세스 (플러그인 헤더에 해당 권한을 선언해야 함)

#### 플러그인 환경

- Node.js가 설치되어 PATH에 추가되어 있어야 합니다.
- 플러그인 파일을 현재 디렉터리의 `plugins/` 폴더에 넣고 확장자는 `.js` 또는 `.mjs`로 합니다.
- 플러그인 실행 시 `globalThis.yunmo`가 준비되어 있습니다.

#### 권한 모델 (선언적 권한 부여)

기본 기능(편집기 읽기/쓰기, 컨트롤 관리, `pyImport` 등)은 기본적으로 모든 플러그인에 개방되어 있습니다. **고권한 기능**(구성 읽기/쓰기, 클립보드, 환경 변수, 명령 실행, 파일 시스템 향상, 파일/URL 열기, 통합 UI 대화 상자)은 플러그인 파일 헤더에 `@permission <이름>`을 선언해야 메인 프로세스가 허용합니다. 선언되지 않은 경우 거부되며 `missing permission` 오류가 반환됩니다.

```javascript
/**
 * 권한 선언 예시: 사용하는 권한을 파일 상단에 주석으로 달면 됩니다
 * @permission config
 * @permission clipboard
 * @permission exec
 * @permission filesystem
 */
```

| 권한 이름 | 허용되는 API |
| --- | --- |
| `config` | `getConfig()` / `setConfig()` / `getRecentFiles()` |
| `clipboard` | `clipboardRead()` / `clipboardWrite(text)` |
| `env` | `getEnv(name?)` |
| `exec` | `execCommand({...})` (외부 명령 실행) |
| `filesystem` | `listDir()` / `readFileBinary()` / `writeFileBinary()` / `appendFile()` / `moveFile()` / `removeFile()` / `pathExists()` |
| `open` | `openUrl(url)` / `openFile({path, app?})` |
| `ui` | `openFileDialog()` / `saveFileDialog()` / `inputDialog()` / `showStatusMessage()` / `showAlert()` |

> 모든 새로운 API와 권한 선언을 다루는 전체 예시는 `src/plugins/example_advanced.js`에서 확인할 수 있습니다.

#### 예시: 기본 Node.js 플러그인

```javascript
// hello-world.js
// Node.js 내장 모듈 사용 (Node.js 확장)
const os = require('os');

async function main() {
  yunmo.log('Hello from Yunmo Note Plugin!');
  yunmo.log('Platform: ' + os.platform() + ' | Arch: ' + os.arch());

  // 편집기 내용 읽기
  const text = await yunmo.getEditorText();
  yunmo.log('Editor contains ' + text.length + ' chars');
}

main();
```

#### 예시: GUI 컨트롤 추가

Node.js 플러그인은 메인 창 오른쪽의 플러그인 패널에 컨트롤을 추가할 수 있습니다. 컨트롤 클릭 이벤트는 `click_<핸들>` 형식으로 플러그인에 전달됩니다.

```javascript
// gui-demo.js
async function main() {
  // 레이블과 버튼을 만들고 컨트롤 핸들을 얻음
  const status = await yunmo.createWidget('QLabel', { text: '파일을 선택하세요' });
  const fileInput = await yunmo.createWidget('QLineEdit', { placeholder: '내용 입력…' });
  const countBtn = await yunmo.createWidget('QPushButton', { text: '단어 수 세기' });

  // 컨트롤을 플러그인 패널에 배치
  await yunmo.addToLayout(fileInput);
  await yunmo.addToLayout(countBtn);

  // 버튼 클릭 이벤트 수신 (click_<핸들>)
  yunmo.on('click_' + countBtn, async () => {
    const text = await yunmo.getText(fileInput);
    const words = text.trim() === '' ? 0 : text.trim().split(/\s+/).length;
    await yunmo.setText(status, `${words}개 단어, ${text.length}자 입력됨`);
  });
}
main();
```

> 설명: `createWidget`은 컨트롤 핸들을 반환합니다. `click_<핸들>`은 컨트롤 클릭 이벤트 이름에 해당합니다.

지원되는 컨트롤 유형: `QLabel`, `QPushButton`, `QLineEdit`, `QPlainTextEdit`, `QTextEdit`, `QCheckBox`, `QComboBox`, `QSpinBox`, `QListWidget`.

#### 예시: 외부 Python 라이브러리 호출

```javascript
// python-demo.js
async function main() {
  // 외부 Python 라이브러리 가져오기 (설치되어 있으면 됨)
  const np = await yunmo.pyImport('numpy');

  // 메서드 호출: await obj.method(...)
  const arr = await np.array([1, 2, 3, 4, 5]);
  const mean = await arr.mean();
  yunmo.log('numpy mean = ' + mean);

  // 속성 값 가져오기: await obj.attr
  const np_version = await np.__version__;
  yunmo.log('numpy version = ' + np_version);
}
```

`pyImport`는 **지연 체인 프록시**를 반환합니다: `await obj.attr`은 속성을 가져오고, `await obj.method(args)`는 메서드를 호출합니다. 프록시 객체를 다른 Python 호출의 인수로 전달해야 하는 경우 프록시를 직접 전달하면 됩니다. 객체가 더 이상 필요하지 않으면 `yunmo.pyRelease(obj._handle)`로 핸들을 해제할 수 있습니다.

#### 예시: 새로운 API 및 권한 선언

고권한 API는 파일 상단에 권한을 선언해야 합니다. 다음 예시는 편집기 향상, 구성, 클립보드, 파일 시스템 등 새로운 기능의 사용법을 보여줍니다(전체 예시는 `src/plugins/example_advanced.js` 참조):

```javascript
// power-demo.js
// @permission config
// @permission clipboard
// @permission filesystem

async function main() {
  // 편집기 향상 (권한 불필요)
  const chars = await yunmo.getCharacterCount();
  const text = await yunmo.getEditorText();
  await yunmo.setSelection(0, text.length);
  await yunmo.replaceSelectedText('바뀐 텍스트');

  // 세션 / 구성 (@permission config)
  await yunmo.setConfig('my_toggle', true);
  const t = await yunmo.getConfig('my_toggle');
  const recent = await yunmo.getRecentFiles();
  yunmo.log('toggle=' + t + ' recent=' + recent.length);

  // 클립보드 (@permission clipboard)
  await yunmo.clipboardWrite('플러그인에서');
  yunmo.log('clipboard=' + await yunmo.clipboardRead());

  // 파일 시스템 (@permission filesystem)
  const info = await yunmo.getPluginInfo();
  const entries = await yunmo.listDir(info.plugin_dir);
  yunmo.log('플러그인 디렉터리 항목: ' + entries.length);

  // 외부 명령 실행 / 환경 변수 (각각 @permission exec / env 선언 필요)
  // const r = await yunmo.execCommand({ args: ['echo', 'hi'] });
  // const path = await yunmo.getEnv('PATH');
}
main();
```

#### yunmo API 개요

**기본 (권한 불필요)**

| 메서드 | 설명 |
| --- | --- |
| `log(...args)` | 로그 출력 |
| `getEditorText()` / `setEditorText(text)` | 편집기 내용 읽기 / 쓰기 |
| `getSelectedText()` / `replaceSelectedText(text)` / `insertText(text)` | 선택 영역 작업 |
| `getCursorPosition()` / `setCursorPosition(block, column)` | 커서 가져오기 / 위치 지정 (block은 0부터 시작) |
| `getBlockCount()` | 문서 전체 줄(블록) 수 |
| `getLineText(line)` | 지정된 줄 내용 읽기 |
| `getEditorPath()` | 현재 파일 경로 |
| `getCharacterCount()` | 문서 전체 문자 수 |
| `getSelection()` / `setSelection(start, end)` | 선택 영역 읽기 / 설정 ({start, end, text}) |
| `insertTextAt(position, text)` | 지정된 문서 위치에 텍스트 삽입 |
| `getDocumentModified()` / `setDocumentModified(bool)` | 문서 "저장되지 않음" 플래그 읽기 / 설정 |
| `createWidget(type, props)` | 컨트롤 생성, 핸들 반환 (props는 text / placeholder / checked 지원) |
| `setText(handle, text)` / `getText(handle)` | 컨트롤 텍스트 읽기 / 설정 |
| `setWidgetProperty(handle, prop, value)` / `getWidgetProperty(handle, prop)` | 컨트롤 속성 설정 / 읽기 (enabled / visible / tooltip 등) |
| `setWidgetItems(handle, items)` | QComboBox / QListWidget 항목 설정 |
| `getCurrentIndex(handle)` / `setCurrentIndex(handle, index)` | 현재 선택된 인덱스 읽기 / 설정 |
| `getCurrentItemText(handle)` | 현재 선택된 항목 텍스트 읽기 |
| `setWidgetChecked(handle, checked)` / `getWidgetChecked(handle)` | QCheckBox 선택 상태 읽기 / 설정 |
| `addToLayout(handle, index?)` | 컨트롤을 플러그인 패널에 배치 |
| `clearPluginPanel()` | 플러그인 패널의 컨트롤 지우기 |
| `on(name, handler)` / `off(name, handler?)` | 메인 프로세스 이벤트 수신 / 제거 (컨트롤 클릭 `click_<handle>`, 전환 `switch_<handle>`, 텍스트 변경 `change_<handle>`, 체크 `toggled_<handle>` 등) |
| `showMessage(level, title, text)` | 메시지 상자 표시 (level: info / warning / question / critical) |
| `getWindowTitle()` / `setWindowTitle(title)` | 메인 창 제목 읽기 / 설정 |
| `getSystemInfo()` | 시스템 / Python / Node 환경 정보 가져오기 |
| `getPluginInfo()` | 현재 플러그인의 경로, 이름 등 메타 정보 가져오기 |
| `getLanguage()` | 현재 UI 언어 코드 가져오기 |
| `getCurrentFileFormat()` | 현재 문서 형식 (json / md / html …) |
| `getAppTitle()` | 메인 창 제목 |
| `readFile(path)` / `writeFile(path, content)` | 메인 프로세스를 통해 파일 읽기/쓰기 (크로스 플랫폼) |
| `pyImport(moduleName)` | 외부 Python 라이브러리 가져오기, 프록시 객체 반환 |
| `pyCall(handle, args)` | 가져온 Python 객체 호출, 원시 값 또는 객체 프록시 반환 |
| `pyExecute(code)` | 임의의 Python 코드 실행, `repr` 반환 |
| `pyRelease(handle)` | 더 이상 사용하지 않는 Python 객체 핸들 해제 (메모리 회수) |
| `finish(result)` | 플러그인 종료 및 결과 반환 |

**권한 선언 필요 (위 권한 모델 참조)**

| 메서드 | 필요한 권한 | 설명 |
| --- | --- | --- |
| `getConfig(key?)` / `setConfig(key, value)` | `config` | 애플리케이션 구성 읽기 / 쓰기 (key 생략 시 전체 반환) |
| `getRecentFiles()` | `config` | 최근에 연 파일 목록 |
| `clipboardRead()` | `clipboard` | 시스템 클립보드 읽기 |
| `clipboardWrite(text)` | `clipboard` | 시스템 클립보드에 쓰기 |
| `getEnv(name?)` | `env` | 환경 변수 읽기 (name 생략 시 전체 반환) |
| `execCommand({args \| cmd, timeout?, capture?})` | `exec` | 외부 명령 실행, `{code, stdout, stderr}` 반환 |
| `listDir(path)` | `filesystem` | 디렉터리 나열, 항목 배열 반환 (is_dir / size 포함) |
| `pathExists(path)` | `filesystem` | 경로 존재 여부 확인 |
| `readFileBinary(path)` / `writeFileBinary({path, base64})` | `filesystem` | 바이너리 읽기/쓰기 (base64) |
| `appendFile(path, content)` | `filesystem` | 텍스트 추가 |
| `moveFile(src, dst)` | `filesystem` | 이동 / 이름 변경 |
| `removeFile(path)` | `filesystem` | 파일 또는 디렉터리 삭제 |
| `openUrl(url)` | `open` | 시스템 기본 브라우저로 URL 열기 |
| `openFile({path, app?})` | `open` | 시스템 기본 프로그램(또는 지정된 app)으로 파일 열기 |
| `openFileDialog({title?, dir?, filter?})` | `ui` | 파일 열기 대화 상자, 경로 반환 (취소 시 빈 문자열) |
| `saveFileDialog({title?, dir?, filter?})` | `ui` | 파일 저장 대화 상자, 경로 반환 |
| `inputDialog({title?, label?, default?})` | `ui` | 입력 대화 상자, `{ok, text}` 반환 |
| `showStatusMessage(text, timeout?)` | `ui` | 하단 상태 표시줄에 임시 메시지 표시 |
| `showAlert({level, title, text})` | `ui` | 메시지 상자 표시 (level: info / warning / critical / question) |

> 권한이 선언되지 않은 경우 위의 보호된 메서드는 Promise를 `reject`하며 오류 메시지에 `missing permission`이 포함됩니다.

#### 플러그인 설치 및 사용

1. **플러그인 파일 배치**: 플러그인 파일(.js/.mjs)을 현재 디렉터리의 `plugins/` 폴더에 넣습니다
2. **애플리케이션에서 로드**:
   - Yunmo Note 열기
   - 메뉴 표시줄에서 "플러그인" → "플러그인 로드" 선택
   - 플러그인 파일 선택
3. **플러그인 실행**:
   - 메뉴 표시줄에서 "플러그인" → "플러그인 실행" 선택
   - 표시되는 대화 상자에서 실행할 플러그인 선택
4. **플러그인 관리**:
   - 메뉴 표시줄에서 "플러그인" → "플러그인 관리" 선택
   - 설치된 플러그인을 보고, 새로 고치고, 삭제할 수 있습니다

> Yunmo Note는 `.bat` 배치 플러그인 및 `.vbs` VBScript 플러그인 지원을 중단하고 Node.js (.js/.mjs) 플러그인과 .qss 스타일 플러그인만 유지합니다.

#### 플러그인 보안 주의 사항

1. **신뢰할 수 있는 플러그인만 실행**: 플러그인은 파일 시스템과 네트워크에 액세스할 수 있습니다
2. **소스 코드 검사**: 실행 전에 반드시 플러그인의 소스 코드를 검사하세요
3. **권한 제어**: 플러그인은 파일 헤더에 선언한 후에만 해당 고권한 기능(`config` / `exec` / `filesystem` / `clipboard` 등)을 얻습니다. 기본 기능은 기본적으로 개방되어 있습니다. 알 수 없는 출처의 플러그인을 설치하기 전에 해당 `@permission` 선언이 예상과 일치하는지 확인하세요. 선언적 권한 부여에도 불구하고 플러그인은 프로그램을 실행하는 사용자의 시스템 권한으로 실행됩니다. 출처를 알 수 없는 플러그인을 실행하지 마세요!!!
4. **샌드박스 제한**: 일부 시스템은 스크립트 실행에 추가 보안 제한을 적용할 수 있습니다

---

## 감사의 글

- 무료 아이콘 리소스를 제공해 주신 [Alibaba Iconfont](https://www.iconfont.cn)에 감사드립니다
- 무료 파일 저장 서비스를 제공해 주신 [Lanzou Cloud](https://lanzou.com)에 감사드립니다
- 모든 후원자에게 감사드립니다
- 피드백을 제공해 주신 모든 테스터와 사용자에게 감사드립니다
##### 후원자 감사 명단
###### 현재 없음

---

## 후원
 Yunmo Note가 도움이 된다고 생각하시면 [후원](https://afdian.com/a/hotsmp)을 통해 개발을 지원해 주시기 바랍니다.
 또한 제안이나 의견이 있으시면 [작성자의 개인 이메일](mailto:liuchimo@outlook.com)을 통해 저에게 알려주시기 바랍니다

---

## 라이선스
###### Apache License 2.0

---

## 법적 고지 및 이용 약관 (T&C)
#### 이 프로젝트의 바이너리 소프트웨어를 사용하거나 프로젝트 소스 코드를 배포하기 전에 이 항목을 읽어야 합니다.

1. 이 프로젝트는 Apache License 2.0에 따라 라이선스가 부여됩니다. 이 프로젝트와 함께 Apache License 2.0 사본을 받아야 합니다. 받지 못한 경우 [https://www.apache.org/licenses/LICENSE-2.0.txt](https://www.apache.org/licenses/LICENSE-2.0.txt)를 참조하세요
2. 이 프로젝트를 모든 형태(소스 코드 및 목적 코드 포함)로 사용, 복사, 수정 또는 배포할 때는 Apache License 2.0의 조건을 준수해야 합니다.
3. 이 프로젝트로 인해 또는 이 프로젝트와 관련하여 발생하는 모든 분쟁은 양 당사자가 우호적으로 협상하여 해결해야 합니다. 일방이 타방에게 서면으로 통지한 날로부터 30일 이내에 협상이 성립되지 않으면, 어느 당사자든 이 프로젝트의 현재 주요 유지관리자의 상거소지 관할 인민법원에 소송을 제기할 수 있습니다.
4. 이 문서의 체결, 효력, 해석, 이행 및 분쟁 해결은 중화인민공화국 대륙 지역 법률(홍콩, 마카오, 대만 지역 법률 제외)을 적용합니다.


###### 저작권 © LCM_MC 2026 명시적으로 부여되지 않은 모든 권리를 보유합니다
###### Copyright © LCM_MC 2026. All rights not expressly granted are reserved.
