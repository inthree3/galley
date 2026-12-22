# latex-live-preview

[English](#english) · [한국어](#한국어)

---

## English

A zero-dependency local split-pane LaTeX editor with live PDF preview and word-level **user vs. agent** authorship provenance tracking.

Built for writing papers side-by-side with coding agents (Claude Code, Codex, etc.): edit directly in a browser tab while an agent edits the same `.tex`/`.bib` files on disk, watch the PDF recompile automatically with `tectonic`, and keep a clear record of which words you wrote vs. which words the agent wrote.

### Features

- **Side-by-side browser editor & live PDF preview** — CodeMirror 5 on the left, pdf.js on the right, with a resizable divider, zoom / fit-width controls, and a toggleable editor pane.
- **Auto-save & instant recompile** — Edits auto-save after 800 ms (or `Cmd-S` / `Ctrl-S`), triggering `tectonic --keep-logs` and refreshing the PDF preview.
- **External change detection & conflict guard** — Changes made by another editor or AI agent are picked up automatically; if both sides edit the same file, you're prompted to overwrite or reload instead of silently losing work.
- **Optional page-limit warning** — Pass `--max-pages N` to highlight the top bar whenever the compiled PDF exceeds `N` pages.
- **One-click PDF download** — Flushes unsaved edits, waits for the latest compile, and downloads a timestamped PDF.
- **Word-level authorship provenance (`provenance.py`)** — Tracks every `.tex`/`.bib` token in `<project>/.provenance/`:
  - `user` — saved through the browser editor
  - `agent` — changed externally on disk
  - `pre` — already present when tracking began
- **Zero Python dependencies** — Standard library only (loads CodeMirror 5 and pdf.js from cdnjs in the browser).

### Requirements

- Python 3.8+
- [tectonic](https://tectonic-typesetting.github.io/) available on `PATH`

### Quick Start

```bash
git clone https://github.com/inthree3/latex-live-preview.git
cd /path/to/your-latex-project

python3 /path/to/latex-live-preview/preview.py
```

Or pass the project directory explicitly:

```bash
python3 preview.py --dir /path/to/your-latex-project --main main.tex --max-pages 8
```

Then open `http://127.0.0.1:23630` (opened automatically unless `--no-open` is passed).

### CLI Options

| Flag | Default | Description |
| --- | --- | --- |
| `--dir PATH` | current directory | LaTeX project directory to watch and serve |
| `--main FILE` | `main.tex` | Main `.tex` file path relative to `--dir` |
| `--max-pages N` | *(none)* | Highlight the status bar when the PDF exceeds `N` pages |
| `--port PORT` | `23630` | Localhost port to bind |
| `--no-open` | `false` | Do not open the browser automatically |

### Provenance Tracking

`preview.py` automatically updates `<project>/.provenance/` whenever you save in the browser (`user`) or when an external edit is detected (`agent`).

Inspect provenance from the command line:

```bash
# Show only user-authored spans with line numbers and timestamps
python3 provenance.py --dir /path/to/your-latex-project show main.tex

# Show all spans (user, agent, pre)
python3 provenance.py --dir /path/to/your-latex-project show main.tex --all

# Print word-count breakdown per file
python3 provenance.py --dir /path/to/your-latex-project stats

# Manually sync external edits as `agent`
python3 provenance.py --dir /path/to/your-latex-project sync
```

Tip: add `.provenance/` to your paper repository's `.gitignore` if you want to keep authorship logs local.

### Security Note

The server binds strictly to `127.0.0.1` and validates paths against the project root and `Origin` headers on `POST /src`. It is intended for local single-user use only.

---

## 한국어

파이썬 외부 패키지 없이 실행되는 로컬 분할 화면 LaTeX 편집기입니다. 브라우저 탭에서 논문을 편집하면 오른쪽 PDF 미리보기가 실시간으로 갱신되며, 단어 단위로 **사용자(`user`)와 에이전트(`agent`) 작성 구간을 구분해 기록**합니다.

코딩 에이전트(Claude Code, Codex 등)와 나란히 논문을 쓸 때 유용합니다. 브라우저 탭에서는 내가 직접 글을 쓰고, 에이전트가 디스크의 `.tex`/`.bib` 파일을 수정해도 자동으로 감지·재컴파일하며, 어떤 단어를 누가 썼는지 기록으로 남길 수 있습니다.

### 주요 기능

- **분할 편집기 & 실시간 PDF 미리보기** — 왼쪽 CodeMirror 5 편집기, 오른쪽 pdf.js 뷰어. 분할선 드래그, 확대/축소, 폭 맞춤, 편집기 숨김/표시 지원.
- **자동 저장 & 자동 컴파일** — 수정 후 0.8초 뒤(또는 `Cmd-S` / `Ctrl-S`) 자동 저장되며 `tectonic --keep-logs`로 다시 컴파일해 PDF를 갱신합니다.
- **외부 변경 감지 & 충돌 방지** — 에이전트나 다른 편집기가 파일을 바꾸면 자동으로 편집기·미리보기에 반영됩니다. 동시에 수정된 경우 덮어쓰기/불러오기를 묻습니다.
- **선택적 페이지 제한 경고** — `--max-pages N`을 지정하면 PDF가 `N`페이지를 넘을 때 상단 바가 빨간색 경고로 바뀝니다.
- **PDF 다운로드** — 저장되지 않은 내용을 저장·재컴파일한 뒤 타임스탬프가 붙은 PDF를 내려받습니다.
- **단어 단위 작성자 기록 (`provenance.py`)** — `.tex`/`.bib` 변경을 `<프로젝트>/.provenance/`에 기록합니다:
  - `user` — 브라우저 편집기에서 저장한 내용
  - `agent` — 디스크에서 외부(에이전트 등)가 수정한 내용
  - `pre` — 추적을 시작하기 전부터 있던 내용
- **파이썬 의존성 없음** — 표준 라이브러리만 사용합니다 (CodeMirror 5와 pdf.js는 브라우저에서 cdnjs로 로드).

### 요구 사항

- Python 3.8 이상
- `PATH`에 설치된 [tectonic](https://tectonic-typesetting.github.io/)

### 빠른 시작

```bash
git clone https://github.com/inthree3/latex-live-preview.git
cd /path/to/your-latex-project

python3 /path/to/latex-live-preview/preview.py
```

또는 프로젝트 경로를 직접 지정해 실행할 수 있습니다:

```bash
python3 preview.py --dir /path/to/your-latex-project --main main.tex --max-pages 8
```

실행하면 `http://127.0.0.1:23630`이 자동으로 열립니다 (`--no-open`으로 비활성화 가능).

### CLI 옵션

| 옵션 | 기본값 | 설명 |
| --- | --- | --- |
| `--dir PATH` | 현재 디렉토리 | 감시·서빙할 LaTeX 프로젝트 폴더 |
| `--main FILE` | `main.tex` | `--dir` 기준 메인 `.tex` 파일 경로 |
| `--max-pages N` | *(없음)* | PDF가 `N`페이지를 넘으면 상단 바에 경고 표시 |
| `--port PORT` | `23630` | 로컬 서버 포트 |
| `--no-open` | `false` | 브라우저 자동 열기 끄기 |

### 작성자 기록(Provenance) 확인

브라우저 편집기에서 저장한 변경은 `user`로, 외부에서 디스크가 수정된 변경은 `agent`로 `<프로젝트>/.provenance/`에 자동 기록됩니다.

```bash
# 내가 직접 쓴 구간만 줄 번호·시각과 함께 보기
python3 provenance.py --dir /path/to/your-latex-project show main.tex

# 전체 작성자 구간(user, agent, pre) 보기
python3 provenance.py --dir /path/to/your-latex-project show main.tex --all

# 파일별 작성자 단어 수·비율 통계
python3 provenance.py --dir /path/to/your-latex-project stats

# 외부 변경 사항을 수동으로 agent로 기록
python3 provenance.py --dir /path/to/your-latex-project sync
```

팁: 논문 레포지토리에서는 `.provenance/`를 `.gitignore`에 추가해 로컬에만 보관하는 것을 권장합니다.

### 보안 참고

서버는 `127.0.0.1`에만 바인딩되며, 프로젝트 루트 밖 경로 접근과 `POST /src`의 교차 출처 요청을 차단합니다. 로컬 단일 사용자 환경을 전제로 설계되었습니다.

---

## License

MIT
