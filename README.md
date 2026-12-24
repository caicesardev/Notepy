<div align="center">

<img src="res/logo/notepy.png" alt="Notepy logo" width="112">

# Notepy

A fast desktop notepad with tabs, Markdown preview and a legal pad theme.

[![Latest release](https://img.shields.io/github/v/release/caicesardev/Notepy?color=2A48C6)](https://github.com/caicesardev/Notepy/releases/latest)
[![License: MIT](https://img.shields.io/github/license/caicesardev/Notepy?color=FFD84D)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-2A48C6)](https://www.python.org)
[![PySide6](https://img.shields.io/badge/PySide6-6.12-2A48C6)](https://doc.qt.io/qtforpython-6/)

[Download for Windows](https://github.com/caicesardev/Notepy/releases/latest) · [Changelog](CHANGELOG.md) · [Report a bug](https://github.com/caicesardev/Notepy/issues)

</div>

![Notepy editing a Markdown document next to its live preview](res/screenshots/markdown-preview.png)

## Install

Download `Notepy-<version>-windows-x64.exe` from the [latest release](https://github.com/caicesardev/Notepy/releases/latest) and run it. There is nothing to install.

The executable is not signed, so Windows SmartScreen may show a warning the first time you open it.

To run it from source, see [Development](#development).

## Features

**Writing**
- Tabs you can reorder, reopen after closing and restore on the next start.
- Live Markdown preview with tables, task lists and local images.
- Line tools: duplicate, move, delete, sort, remove duplicates and trim trailing spaces.
- Upper case, lower case and title case for the selection or the current word.
- Word count, line numbers, word wrap and zoom from 10% to 500%.

**Files**
- Detects UTF-8, UTF-8 BOM, UTF-16 and ANSI, and keeps the encoding and line endings when saving.
- Click the encoding or line ending in the status bar to change it.
- Asks before saving if the chosen encoding cannot store some characters.
- Tells you when another program has changed the open file.
- Prints and exports to PDF, with formatting when the Markdown preview is open.

### Find and replace

The search bar highlights every match as you type and shows how many there are. It supports match case, whole words and regular expressions with groups (`\1`). *Replace all* is a single undo step.

![Replacing text with a regular expression in the dark theme](res/screenshots/find-replace.png)

### Themes

Light, dark, legal pad or the same as your system. Changes apply immediately to every open window.

![The legal pad theme and the settings dialog](res/screenshots/legal-pad.png)

### Languages

English, Spanish, Brazilian Portuguese, French, German, Italian, Japanese and Simplified Chinese. Notepy starts in your system language and can switch without restarting.

![Notepy in Spanish, Japanese, German and Chinese](res/screenshots/languages.png)

## Keyboard shortcuts

| Action | Shortcut |
|---|---|
| New tab / new window | `Ctrl+N` / `Ctrl+Shift+N` |
| Close tab / reopen closed tab | `Ctrl+W` / `Ctrl+Shift+T` |
| Next / previous tab | `Ctrl+Tab` / `Ctrl+Shift+Tab` |
| Open / save / save as | `Ctrl+O` / `Ctrl+S` / `Ctrl+Shift+S` |
| Find / replace | `Ctrl+F` / `Ctrl+H` |
| Next / previous match | `F3` / `Shift+F3` |
| Go to line | `Ctrl+G` |
| Insert time and date | `F5` |
| Duplicate / delete line | `Ctrl+D` / `Ctrl+Shift+K` |
| Move line up / down | `Alt+Up` / `Alt+Down` |
| Upper case / lower case | `Ctrl+Shift+U` / `Ctrl+Shift+L` |
| Markdown preview | `Ctrl+M` |
| Word wrap | `Alt+Z` |
| Zoom in / out / reset | `Ctrl++` / `Ctrl+-` / `Ctrl+0` |
| Full screen | `F11` |
| Settings | `Ctrl+,` |

## Development

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
cd app
python main.py
```

| Task | Command |
|---|---|
| Run the tests (from `app`) | `python -m unittest discover -s tests` |
| Regenerate logo, translations, UI and resources | `python tools/build_assets.py` |
| Regenerate the README screenshots | `python tools/build_screenshots.py` |
| Build the Windows executable | `powershell -ExecutionPolicy Bypass -File build.ps1` |

Run `tools/build_assets.py` after changing a `.ui` file, a `.ts` file, an icon or any text shown to the user.

### Translations

The translations have not been reviewed by native speakers, so corrections are welcome. Edit `app/translations/notepy_<language>.ts` with a text editor or Qt Linguist (`pyside6-linguist`), run `python tools/build_assets.py` and open a pull request.

To add a language:

1. Copy an existing `.ts` file, change its `language` attribute and translate it.
2. Add the language to `app/src/models/language.py`.
3. List its `.qm` file in `app/resources.qrc`.
4. Run `python tools/build_assets.py` and the tests, which check that nothing is missing.

### Project structure

```
app/
├── main.py             Entry point
├── resources.qrc       Logo, icons and translations embedded in the app
├── src/
│   ├── models/         Languages, themes, encodings, line endings and search options
│   ├── services/       Text decoding, search, transforms, theming, localization and printing
│   ├── settings/       Stored preferences
│   ├── widgets/        Editor, tabs, find bar, Markdown preview and status bar
│   └── windows/        Main window, prompts, settings and window management
├── tests/
├── translations/       Qt Linguist files
└── ui/                 Qt Designer files and generated code
res/                    Logo, icons and screenshots
tools/                  Asset and screenshot generators
```

## License

[MIT](LICENSE)
