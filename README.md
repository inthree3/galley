<div align="center">

[![Galley — Who wrote this? Live LaTeX editor with word-by-word edit tracking](./.github/assets/red-orange/hero.png)](https://github.com/inthree3/galley)

[![Python](https://img.shields.io/badge/python-3.8%2B-FF4D00?labelColor=111111&logo=python&logoColor=white&style=flat-square)](#prerequisites)
[![Dependencies](https://img.shields.io/badge/Python%20dependencies-zero-FF4D00?labelColor=111111&style=flat-square)](#features)
[![Engine](https://img.shields.io/badge/engine-tectonic-FF4D00?labelColor=111111&style=flat-square)](https://tectonic-typesetting.github.io/)
[![GitHub Stars](https://img.shields.io/github/stars/inthree3/galley?color=FF4D00&labelColor=111111&style=flat-square)](https://github.com/inthree3/galley/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/inthree3/galley?color=FF4D00&labelColor=111111&style=flat-square)](https://github.com/inthree3/galley/network/members)
[![GitHub Issues](https://img.shields.io/github/issues/inthree3/galley?color=FF4D00&labelColor=111111&style=flat-square)](https://github.com/inthree3/galley/issues)
[![License](https://img.shields.io/badge/license-MIT-FF4D00?labelColor=111111&style=flat-square)](#license)

[![English](https://img.shields.io/badge/English-FF4D00?style=flat-square)](README.md) [![한국어](https://img.shields.io/badge/한국어-FF4D00?style=flat-square)](README.ko.md)

</div>

**Galley** is a local LaTeX editor with a live PDF preview. See which words you wrote in the browser and which changed on disk.

**Zero Python dependencies.** Bring Python 3.8+ and Tectonic for PDF compilation. No `pip install` or virtual environment required.

## Quick Start

On macOS with Homebrew, install any missing tools. If you already have them, skip this step. For other platforms, see [Installation](#installation).

```bash
brew install python tectonic
```

Clone Galley and open the sample paper.

```bash
git clone https://github.com/inthree3/galley.git
cd galley
python3 preview.py --dir examples/berkeley
```

Your browser opens the [local editor](http://127.0.0.1:23630). Edit a sentence on the left and watch the PDF update on the right. The first compile can take longer while Tectonic downloads files.

**To open your own paper**, stop the demo with `Ctrl+C`. From the `galley` directory, replace the path below with the folder containing your `main.tex`.

```bash
python3 preview.py --dir ~/papers/my-paper
```

[![Sample paper](https://img.shields.io/badge/Sample%20paper-FF4D00?style=flat-square)](examples/berkeley/main.tex) [![Prerequisites](https://img.shields.io/badge/Prerequisites-FF4D00?style=flat-square)](#prerequisites)

| Editor & Live PDF Preview (Light) | Editor & Live PDF Preview (Dark) |
|:---:|:---:|
| ![Editor and Live PDF Preview in Light Mode](.github/assets/red-orange/preview-light.png) | ![Editor and Live PDF Preview in Dark Mode](.github/assets/red-orange/preview-overview.png) |

| Page-Limit Warning (`--max-pages`) | Compile Error Drawer (Previous PDF Preserved) |
|:---:|:---:|
| ![Page-Limit Warning Banner](.github/assets/red-orange/preview-page-limit.png) | ![Compile Error Drawer](.github/assets/red-orange/preview-compile-error.png) |

<div align="center">

| Authorship Provenance CLI (`provenance.py`) |
|:---:|
| <img alt="Authorship Provenance CLI Output" src=".github/assets/red-orange/preview-provenance.png" width="760px" /> |

</div>

## Overview

Galley keeps your manuscript on disk. It labels edits by **where they were saved**. Even your own edits in another editor count as `agent`.

| Label | Source | Recorded When | Data Location |
|-------|--------|---------------|---------------|
| `user` | Browser editor (`preview.py`) | Edits saved via `POST /src` on `127.0.0.1` | `<project>/.provenance/<file>.json` |
| `agent` | External disk edits | Changes detected by the watcher or `provenance.py sync` | `<project>/.provenance/<file>.json` |
| `pre` | Initial snapshot | Content that already existed when tracking started | `<project>/.provenance/<file>.json` |

### Why "user vs. agent" provenance?

Suppose you write a paragraph in Galley and an agent revises one phrase on disk. `provenance.py` compares the two versions token by token. The new words get the `agent` label, while the words you kept retain their `user` label.

## Contents

- [Quick Start](#quick-start)
- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
  - [Prerequisites](#prerequisites)
  - [Running from Any Project](#running-from-any-project)
- [Usage](#usage)
  - [Basic Commands](#basic-commands)
  - [CLI Options](#cli-options)
  - [Provenance Tracking](#provenance-tracking)
  - [Working Side-by-Side with Agents](#working-side-by-side-with-agents)
  - [Security](#security)
- [Contributing](#contributing)
- [Acknowledgments](#acknowledgments)
- [License](#license)

## Features

- **Split-pane live editor** — CodeMirror 5 with LaTeX (`stex`) syntax highlighting on the left, pdf.js canvas rendering on the right, and a draggable divider.
- **Dark & light themes** — Start in light mode or switch to charcoal with one click. Galley remembers your choice.
- **Auto-fit-width & zoom controls** — Automatically scales the PDF to fit the preview pane on first load, with `−`, `+`, and `Fit` controls persisted in `localStorage`.
- **Auto-save & instant `tectonic` recompile** — Saves 800 ms after typing (or `Cmd-S` / `Ctrl-S`), runs `tectonic --keep-logs`, and hot-refreshes the PDF.
- **External change detection & conflict guard** — Picks up agent edits automatically; concurrent writes return HTTP `409` and prompt you to overwrite or reload instead of silently dropping work.
- **Compile error drawer** — Shows the tail of the `tectonic` error log in a collapsible error panel while keeping the last successful PDF visible underneath.
- **Optional page-limit warning** — Pass `--max-pages N` to highlight the top bar whenever the compiled PDF exceeds `N` pages (handy for conference submissions).
- **One-click PDF download** — Flushes unsaved edits, waits for compilation to finish, and downloads `<stem>-YYYYMMDD-HHMM.pdf`.
- **Word-level authorship provenance** — Tracks `.tex` and `.bib` files per token in `<project>/.provenance/` with a companion CLI (`stats`, `show`, `sync`).
- **Zero Python dependencies** — Standard library only (`http.server`, `difflib`, `subprocess`, `threading`). CodeMirror 5 and pdf.js load from cdnjs in the browser.

## Installation

### Prerequisites

- Install [Python 3.8+](https://www.python.org/downloads/) and [Tectonic](https://tectonic-typesetting.github.io/book/latest/installation/index.html). You also need Git to clone the repository.
- Allow internet access for the browser to load CodeMirror and PDF.js from cdnjs.

Check that both tools are on your `PATH`, then follow [Quick Start](#quick-start).

```bash
python3 --version
tectonic --version
```

### Running from Any Project

You never need to copy scripts into your paper repository. Point `--dir` at any manuscript folder:

```bash
python3 /path/to/galley/preview.py \
  --dir ~/papers/my-paper \
  --main main.tex \
  --max-pages 8
```

## Usage

### Basic Commands

```bash
# Watch current directory and compile main.tex
python3 preview.py

# Watch a different project with a custom main file and page limit
python3 preview.py --dir ./paper --main thesis.tex --max-pages 12

# Run on a custom port without opening a browser tab
python3 preview.py --dir ./paper --port 8080 --no-open
```

### CLI Options

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--dir PATH` | current directory | LaTeX project directory to watch and serve |
| `--main FILE` | `main.tex` | Main `.tex` file path relative to `--dir` |
| `--max-pages N` | *(none)* | Highlight the status bar when the PDF exceeds `N` pages |
| `--port PORT` | `23630` | Localhost port to bind (`127.0.0.1`) |
| `--no-open` | `false` | Do not open the browser automatically |

### Provenance Tracking

Every save through `preview.py` is recorded as `user`; every external disk modification detected by the watcher is recorded as `agent`. State lives inside `<project>/.provenance/` so your `.tex` files stay completely untouched.

```bash
# Word-count breakdown per file
python3 provenance.py --dir ./paper stats

# Show only user-authored spans with line numbers and timestamps
python3 provenance.py --dir ./paper show main.tex

# Show all spans (user, agent, pre)
python3 provenance.py --dir ./paper show main.tex --all

# Manually record unlogged external edits as `agent`
python3 provenance.py --dir ./paper sync
```

> **Tip**: Add `.provenance/` to your paper repository's `.gitignore` if you want to keep attribution logs local.

### Working Side-by-Side with Agents

1. Launch `preview.py` pointing at your paper folder.
2. Keep the browser tab open next to your terminal / coding agent.
3. Edit directly in the browser tab when drafting or polishing prose (`user`).
4. Let your agent revise sections, tables, or citations directly on disk (`agent`).
5. Review the PDF live, and run `provenance.py show main.tex` whenever you want to verify what you wrote yourself.

### Security

- Binds strictly to **`127.0.0.1`** (never exposed on `0.0.0.0`).
- Validates all read/write paths against the project root with `os.path.commonpath`.
- Rejects cross-origin `POST /src` requests by checking the `Origin` header against `Host`.
- Restricts editing and serving to `.tex` / `.bib` sources and the single compiled output PDF.

## Contributing

| [<img alt="GitHub Follow" src="https://img.shields.io/github/followers/inthree3?style=flat-square&logo=github&labelColor=111111&color=FF4D00" width="156px" />](https://github.com/inthree3) | Follow **@inthree3** on GitHub for more research & developer tools. |
| :----- | :----- |
| [<img alt="Star Repo" src="https://img.shields.io/badge/star-Galley-FF4D00?style=flat-square&logo=github&logoColor=white&labelColor=111111" width="156px" />](https://github.com/inthree3/galley) | If this saves you time while drafting papers, consider starring the repository. |
| [<img alt="Report Issues" src="https://img.shields.io/badge/issues-feedback-FF4D00?style=flat-square&logo=github&logoColor=white&labelColor=111111" width="156px" />](https://github.com/inthree3/galley/issues) | Share ideas, edge cases, or bug reports on GitHub Issues. |

Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-change`)
3. Commit your changes
4. Push the branch and open a Pull Request

Keep changes focused and preserve the zero-dependency Python standard library design.

## Acknowledgments

- [Tectonic](https://tectonic-typesetting.github.io/) for fast, self-contained LaTeX compilation
- [CodeMirror 5](https://codemirror.net/5/) for the browser LaTeX editor
- [PDF.js](https://mozilla.github.io/pdf.js/) for crisp client-side PDF rendering
- README layout inspired by [junhoyeo/tokscale](https://github.com/junhoyeo/tokscale)

## License

<p align="center">
  <a href="https://github.com/inthree3/galley">
    <img src=".github/assets/red-orange/footer.png" width="540" alt="Now proofread it. An orange cat peers over a marked-up paper.">
  </a>
</p>

<p align="center">
  <strong>MIT © <a href="https://github.com/inthree3">inthree3</a></strong>
</p>

Released under the [MIT License](LICENSE).

If you find this project useful, **please consider starring it ⭐** or [following @inthree3 on GitHub](https://github.com/inthree3).
