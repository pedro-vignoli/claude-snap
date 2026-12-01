<p align="center">
  <img src="assets/banner.svg" alt="Claude Snap" width="100%">
</p>

**English** | [Português](README.pt-BR.md)

Small Windows tool to show your screen to Claude Code. Press a key, drag over any area of the screen, and the PNG path goes straight to the clipboard, ready to paste in the chat.

## How it works

1. **Start**: run the script and leave it open in the background.
2. **Capture**: press `'` (apostrophe) anywhere and drag the mouse over the area you want.
3. **Save**: the area is saved as `snap_YYYYMMDD_HHMMSS.png` in `~/.claude_snaps`.
4. **Paste**: the file path is copied to the clipboard. Paste it in Claude Code to show the image.

## Highlights

- **One key**: no Print Screen, no saving by hand.
- **Works on every monitor**: the capture covers all connected screens.
- **Visual feedback**: shows the selection size while you drag and a notice in the corner when the file is saved.
- **Easy to cancel**: `Esc` cancels, and a tiny selection is ignored.
- **Fully local**: no network access. Captures stay on your computer.

## Requirements

- Windows 10 or 11 and Python 3.10 or newer.

## How to run

```
git clone https://github.com/pedro-vignoli/claude-snap.git
cd claude-snap
pip install -r requirements.txt
python claude-snap.py
```

To run it without a console window, use `pythonw claude-snap.py`. To start it with Windows, create a shortcut in `shell:startup`.

If `pynput` is not installed, the window shows a `Capturar Agora` button instead of the hotkey.

## Settings

| Variable | What |
|----------|------|
| `CLAUDE_SNAP_DIR` | Folder where captures are saved (default `~/.claude_snaps`) |

The hotkey is set in `claude-snap.py`.

## Structure

```
|-- claude-snap.py     window, hotkey, selection and capture
|-- requirements.txt
`-- assets/
    `-- banner.svg
```

## License

[PolyForm Noncommercial 1.0.0](LICENSE). Free to use, change and share for personal and noncommercial purposes. Selling it or using it commercially is not allowed.
