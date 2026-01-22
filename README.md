# Claude Config Manager

A Python-based GUI application to manage configuration files (markdown with frontmatter) for Claude-related tools.

## Features

- **Explorer**: Navigate your configuration directory (`~/.claude`).
- **Editor**: Edit Frontmatter metadata and Markdown body separately.
- **Preview**: Real-time(ish) preview of the markdown content.
- **Safety**: Atomic saves, conflict detection, and backup generation (`*.bak`).
- **Raw Mode**: Edit the entire file as text.

## Requirements

- Python 3.x
- Tkinter (usually included with Python)

## Installation

1. Clone the repository.
2. Install dependencies (optional, primarily for building):
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application directly with Python:

```bash
python main.py
```

The application will automatically create and use `~/.claude` as its root directory.

## Building Executable

You can build a standalone executable using PyInstaller:

```bash
pyinstaller ClaudeManager.spec
```

The output will be in the `dist/` directory.
