<div align="center">

[![Galley — 이 문장, 누가 썼지? 실시간 LaTeX 편집과 단어별 수정 기록](./.github/assets/red-orange/hero.png)](https://github.com/inthree3/galley)

[![Python](https://img.shields.io/badge/python-3.8%2B-FF4D00?labelColor=111111&logo=python&logoColor=white&style=flat-square)](#사전-요구-사항)
[![Dependencies](https://img.shields.io/badge/Python%20dependencies-zero-FF4D00?labelColor=111111&style=flat-square)](#주요-기능)
[![Engine](https://img.shields.io/badge/engine-tectonic-FF4D00?labelColor=111111&style=flat-square)](https://tectonic-typesetting.github.io/)
[![GitHub Stars](https://img.shields.io/github/stars/inthree3/galley?color=FF4D00&labelColor=111111&style=flat-square)](https://github.com/inthree3/galley/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/inthree3/galley?color=FF4D00&labelColor=111111&style=flat-square)](https://github.com/inthree3/galley/network/members)
[![GitHub Issues](https://img.shields.io/github/issues/inthree3/galley?color=FF4D00&labelColor=111111&style=flat-square)](https://github.com/inthree3/galley/issues)
[![License](https://img.shields.io/badge/license-MIT-FF4D00?labelColor=111111&style=flat-square)](#라이선스)

[![English](https://img.shields.io/badge/English-FF4D00?style=flat-square)](README.md) [![한국어](https://img.shields.io/badge/한국어-FF4D00?style=flat-square)](README.ko.md)

</div>

**Galley**는 LaTeX 원고와 실시간 PDF를 나란히 보여 주는 로컬 편집기입니다. 브라우저에서 쓴 단어와 외부에서 수정한 단어를 구분해 기록합니다.

**외부 Python 패키지 0개.** Python 3.8 이상과 PDF 컴파일에 필요한 Tectonic만 준비하세요. `pip install`이나 가상환경 설정은 필요 없습니다.

## 빠른 시작

macOS에서 Homebrew를 사용한다면 아래 명령으로 필요한 도구를 설치하세요. 이미 설치되어 있다면 건너뛰세요. 다른 운영체제는 [설치 안내](#설치)를 참고하세요.

```bash
brew install python tectonic
```

저장소를 복제하고 예제 논문을 여세요.

```bash
git clone https://github.com/inthree3/galley.git
cd galley
python3 preview.py --dir examples/berkeley
```

브라우저에서 [로컬 편집기](http://127.0.0.1:23630)가 열립니다. 왼쪽에서 문장을 고치면 오른쪽 PDF가 갱신됩니다. 처음에는 Tectonic이 필요한 파일을 내려받느라 시간이 걸릴 수 있습니다.

**내 논문을 열려면** 터미널에서 `Ctrl+C`로 예제를 종료한 뒤 `galley` 폴더에서 아래 경로를 내 `main.tex`가 있는 폴더로 바꿔 실행하세요.

```bash
python3 preview.py --dir ~/papers/my-paper
```

[![예제 논문 원문](https://img.shields.io/badge/예제%20논문%20원문-FF4D00?style=flat-square)](examples/berkeley/main.tex) [![사전 요구 사항](https://img.shields.io/badge/사전%20요구%20사항-FF4D00?style=flat-square)](#사전-요구-사항)

| 편집기 & 실시간 PDF 미리보기 (라이트) | 편집기 & 실시간 PDF 미리보기 (다크) |
|:---:|:---:|
| ![라이트 모드 편집기 및 실시간 PDF 미리보기](.github/assets/red-orange/preview-light.png) | ![다크 모드 편집기 및 실시간 PDF 미리보기](.github/assets/red-orange/preview-overview.png) |

| 페이지 제한 경고 (`--max-pages`) | 컴파일 오류 드로어 (이전 PDF 유지) |
|:---:|:---:|
| ![페이지 제한 경고 배너](.github/assets/red-orange/preview-page-limit.png) | ![컴파일 오류 드로어](.github/assets/red-orange/preview-compile-error.png) |

<div align="center">

| 작성자 기록 CLI (`provenance.py`) |
|:---:|
| <img alt="작성자 기록 CLI 출력" src=".github/assets/red-orange/preview-provenance.png" width="760px" /> |

</div>

## 개요

Galley는 원고를 로컬에 저장하고 **어디에서 수정했는지**에 따라 변경 내역을 구분합니다. 다른 편집기에서 직접 수정한 내용도 `agent`로 기록됩니다.

| 라벨 | 출처 | 기록 시점 | 저장 위치 |
|------|------|-----------|-----------|
| `user` | 브라우저 편집기 (`preview.py`) | `127.0.0.1`에서 `POST /src`로 저장할 때 | `<프로젝트>/.provenance/<파일>.json` |
| `agent` | 외부 디스크 변경 | 파일 감시 스레드 또는 `provenance.py sync`가 감지할 때 | `<프로젝트>/.provenance/<파일>.json` |
| `pre` | 초기 스냅샷 | 추적을 시작할 때 이미 존재하던 내용 | `<프로젝트>/.provenance/<파일>.json` |

### 왜 "user vs. agent" 기록이 필요한가요?

Galley에서 한 문단을 쓴 뒤 에이전트가 파일에서 한 구절만 고쳤다고 가정해 보세요. `provenance.py`는 수정 전후를 토큰 단위로 비교해 새로 들어온 단어에만 `agent`를 붙입니다. 그대로 남은 단어는 `user`로 유지됩니다.

## 목차

- [빠른 시작](#빠른-시작)
- [개요](#개요)
- [주요 기능](#주요-기능)
- [설치](#설치)
  - [사전 요구 사항](#사전-요구-사항)
  - [다른 프로젝트에서 실행하기](#다른-프로젝트에서-실행하기)
- [사용법](#사용법)
  - [기본 명령어](#기본-명령어)
  - [CLI 옵션](#cli-옵션)
  - [작성자 기록 확인](#작성자-기록-확인)
  - [에이전트와 나란히 작업하기](#에이전트와-나란히-작업하기)
  - [보안](#보안)
- [기여](#기여)
- [감사의 말](#감사의-말)
- [라이선스](#라이선스)

## 주요 기능

- **분할 화면 실시간 편집기** — 왼쪽 CodeMirror 5 LaTeX(`stex`) 편집기, 오른쪽 pdf.js 렌더링 뷰어, 드래그 가능한 분할선 지원.
- **다크 & 라이트 테마** — 처음에는 라이트 모드로 열립니다. 버튼 한 번으로 다크 모드로 전환할 수 있고, 다음에도 선택한 테마로 열립니다.
- **자동 폭 맞춤 & 확대/축소** — 처음 열 때 미리보기 폭에 맞춰 PDF를 자동 조정하며, `−`, `+`, `Fit` 설정은 `localStorage`에 저장됩니다.
- **자동 저장 & 즉시 `tectonic` 재컴파일** — 입력 후 0.8초 뒤(또는 `Cmd-S` / `Ctrl-S`) 자동 저장되며 `tectonic --keep-logs`로 PDF를 갱신합니다.
- **외부 변경 감지 & 충돌 방지** — 에이전트가 수정한 파일은 자동 반영되며, 동시 수정 시 HTTP `409`를 반환해 덮어쓰기/불러오기를 묻습니다.
- **컴파일 오류 드로어** — 직전 정상 PDF를 화면에 유지한 채 오류 로그를 상단 드로어로 깔끔하게 보여줍니다.
- **선택적 페이지 제한 경고** — `--max-pages N`을 주면 PDF가 `N`페이지를 넘을 때 상단 바가 빨간색 경고로 바뀝니다.
- **원클릭 PDF 저장** — 미저장 내용을 저장·재컴파일한 뒤 `<stem>-YYYYMMDD-HHMM.pdf` 파일로 내려받습니다.
- **단어 단위 작성자 기록** — `.tex`/`.bib` 변경을 `<프로젝트>/.provenance/`에 기록하고 `stats`, `show`, `sync` CLI로 조회합니다.
- **파이썬 의존성 없음** — 표준 라이브러리만 사용합니다 (CodeMirror 5와 pdf.js는 브라우저에서 cdnjs로 로드).

## 설치

### 사전 요구 사항

- [Python 3.8 이상](https://www.python.org/downloads/)과 [Tectonic](https://tectonic-typesetting.github.io/book/latest/installation/index.html)을 설치하세요. 저장소를 복제하려면 Git도 필요합니다.
- 브라우저에서 CodeMirror와 PDF.js를 cdnjs에서 불러오므로 인터넷 연결이 필요합니다.

터미널에서 아래 명령으로 버전을 확인한 뒤 [빠른 시작](#빠른-시작)의 예제를 실행하세요.

```bash
python3 --version
tectonic --version
```

### 다른 프로젝트에서 실행하기

논문 레포에 스크립트를 복사할 필요 없이 `--dir` 옵션으로 경로만 지정하면 됩니다.

```bash
python3 /path/to/galley/preview.py \
  --dir ~/papers/my-paper \
  --main main.tex \
  --max-pages 8
```

## 사용법

### 기본 명령어

```bash
# 현재 디렉토리 감시 및 main.tex 컴파일
python3 preview.py

# 다른 프로젝트 경로, 메인 파일, 페이지 제한 지정
python3 preview.py --dir ./paper --main thesis.tex --max-pages 12

# 브라우저 자동 열기 없이 지정 포트에서 실행
python3 preview.py --dir ./paper --port 8080 --no-open
```

### CLI 옵션

| 옵션 | 기본값 | 설명 |
| :--- | :--- | :--- |
| `--dir PATH` | 현재 디렉토리 | 감시·서빙할 LaTeX 프로젝트 폴더 |
| `--main FILE` | `main.tex` | `--dir` 기준 메인 `.tex` 파일 경로 |
| `--max-pages N` | *(없음)* | PDF가 `N`페이지를 넘으면 상단 바에 경고 표시 |
| `--port PORT` | `23630` | 바인딩할 로컬호스트 포트 (`127.0.0.1`) |
| `--no-open` | `false` | 브라우저 자동 열기 비활성화 |

### 작성자 기록 확인

브라우저 편집기 저장은 `user`, 외부 디스크 수정은 `agent`로 `<프로젝트>/.provenance/`에 기록되므로 원본 `.tex` 파일은 전혀 더럽혀지지 않습니다.

```bash
# 파일별 작성자 단어 수·비율 통계
python3 provenance.py --dir ./paper stats

# 내가 직접 쓴 구간만 줄 번호·시각과 함께 보기
python3 provenance.py --dir ./paper show main.tex

# 전체 작성자 구간(user, agent, pre) 보기
python3 provenance.py --dir ./paper show main.tex --all

# 미기록 외부 변경 사항을 수동으로 agent로 기록
python3 provenance.py --dir ./paper sync
```

> **팁**: 논문 레포의 `.gitignore`에 `.provenance/`를 추가하면 작성자 로그를 로컬에만 보관할 수 있습니다.

### 에이전트와 나란히 작업하기

1. 논문 폴더를 대상으로 `preview.py`를 실행합니다.
2. 터미널·코딩 에이전트 옆에 브라우저 탭을 열어 둡니다.
3. 직접 글을 쓰거나 다듬을 때는 브라우저 탭에서 편집합니다 (`user`).
4. 표, 참고문헌, 문단 정리는 에이전트가 디스크에서 직접 수정하도록 둡니다 (`agent`).
5. 실시간 PDF를 보며 확인하고, 필요할 때 `provenance.py show main.tex`로 내가 직접 쓴 부분을 바로 점검합니다.

### 보안

- **`127.0.0.1`에만 바인딩**됩니다 (`0.0.0.0`에 노출되지 않음).
- `os.path.commonpath`로 프로젝트 루트 밖 경로 접근을 차단합니다.
- `POST /src` 요청의 `Origin`과 `Host`를 검증해 교차 출처 요청을 거부합니다.
- `.tex`/`.bib` 소스 파일과 컴파일된 결과 PDF 하나만 서빙합니다.

## 기여

| [<img alt="GitHub Follow" src="https://img.shields.io/github/followers/inthree3?style=flat-square&logo=github&labelColor=111111&color=FF4D00" width="156px" />](https://github.com/inthree3) | **@inthree3**를 팔로우하고 다른 연구·개발 도구도 만나보세요. |
| :----- | :----- |
| [<img alt="Star Repo" src="https://img.shields.io/badge/star-Galley-FF4D00?style=flat-square&logo=github&logoColor=white&labelColor=111111" width="156px" />](https://github.com/inthree3/galley) | 논문 작성에 도움이 됐다면 Star로 응원해 주세요. |
| [<img alt="Report Issues" src="https://img.shields.io/badge/issues-feedback-FF4D00?style=flat-square&logo=github&logoColor=white&labelColor=111111" width="156px" />](https://github.com/inthree3/galley/issues) | 버그 제보나 아이디어는 GitHub Issues에 남겨주세요. |

기여를 환영합니다!

1. 레포지토리를 Fork합니다.
2. 브랜치를 생성합니다 (`git checkout -b feature/my-change`).
3. 변경 사항을 커밋합니다.
4. 브랜치를 푸시하고 Pull Request를 열어 주세요.

파이썬 표준 라이브러리만 사용하는 간결한 구조를 유지해 주세요.

## 감사의 말

- [Tectonic](https://tectonic-typesetting.github.io/) — 빠르고 독립적인 LaTeX 컴파일 엔진
- [CodeMirror 5](https://codemirror.net/5/) — 브라우저 LaTeX 편집기
- [PDF.js](https://mozilla.github.io/pdf.js/) — 클라이언트 사이드 PDF 렌더링
- README 레이아웃은 [junhoyeo/tokscale](https://github.com/junhoyeo/tokscale)에서 영감을 받았습니다.

## 라이선스

<p align="center">
  <a href="https://github.com/inthree3/galley">
    <img src=".github/assets/red-orange/footer.png" width="540" alt="이제 교정할 차례! 교정쇄 너머로 눈을 내민 치즈 고양이">
  </a>
</p>

<p align="center">
  <strong>MIT © <a href="https://github.com/inthree3">inthree3</a></strong>
</p>

[MIT License](LICENSE)로 배포됩니다.

유용하게 쓰셨다면 **Star ⭐를 눌러 주시거나** [@inthree3를 팔로우](https://github.com/inthree3)해 주세요.
