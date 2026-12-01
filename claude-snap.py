#!/usr/bin/env python3
"""
claude-snap.py — Screen region capture tool for Claude Code
Hotkey: ' (configurável)
Captura uma região da tela e copia o caminho do arquivo pro clipboard.
Cole direto no Claude Code: @/caminho/snap_xxx.png
"""

import tkinter as tk
from tkinter import ttk
import threading
import os
import sys
import datetime
from pathlib import Path
from PIL import ImageGrab, Image, ImageDraw

try:
    import pyperclip
    HAS_CLIPBOARD = True
except ImportError:
    HAS_CLIPBOARD = False

try:
    from pynput import keyboard
    HAS_HOTKEY = True
except ImportError:
    HAS_HOTKEY = False

# ── Config ──────────────────────────────────────────────────────────────────
OUTPUT_DIR = Path(os.environ.get("CLAUDE_SNAP_DIR", Path.home() / ".claude_snaps"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HOTKEY_COMBO = {keyboard.KeyCode(char="'")} if HAS_HOTKEY else None


# ── Colors ───────────────────────────────────────────────────────────────────
COLOR_OVERLAY   = "#000000"
ALPHA_OVERLAY   = 0.35
COLOR_SELECTION = "#00CFFF"
COLOR_CROSSHAIR = "#00CFFF"


class SelectionOverlay:
    """Fullscreen transparent overlay for region selection."""

    def __init__(self, root, on_capture):
        self.on_capture = on_capture
        self.root = root

        self.overlay = tk.Toplevel(self.root)
        self.overlay.attributes("-fullscreen", True)
        self.overlay.attributes("-alpha", ALPHA_OVERLAY)
        self.overlay.attributes("-topmost", True)
        self.overlay.configure(bg=COLOR_OVERLAY)
        self.overlay.config(cursor="crosshair")

        # Escape cancels
        self.overlay.bind("<Escape>", lambda e: self.cancel())
        self.overlay.bind("<ButtonPress-1>", self.on_press)
        self.overlay.bind("<B1-Motion>", self.on_drag)
        self.overlay.bind("<ButtonRelease-1>", self.on_release)

        self.canvas = tk.Canvas(
            self.overlay,
            highlightthickness=0,
            bg=COLOR_OVERLAY,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.start_x = self.start_y = 0
        self.rect_id = None
        self.info_id = None
        self.active = True

        # Hint label
        self.canvas.create_text(
            self.overlay.winfo_screenwidth() // 2,
            30,
            text="Selecione a área  •  ESC para cancelar",
            fill="white",
            font=("Helvetica", 13, "bold"),
        )

        self.overlay.after(50, self.overlay.focus_force)

    def on_press(self, event):
        self.start_x, self.start_y = event.x, event.y
        if self.rect_id:
            self.canvas.delete(self.rect_id)
        if self.info_id:
            self.canvas.delete(self.info_id)

    def on_drag(self, event):
        if self.rect_id:
            self.canvas.delete(self.rect_id)
        if self.info_id:
            self.canvas.delete(self.info_id)

        x0, y0 = min(self.start_x, event.x), min(self.start_y, event.y)
        x1, y1 = max(self.start_x, event.x), max(self.start_y, event.y)
        w, h = x1 - x0, y1 - y0

        self.rect_id = self.canvas.create_rectangle(
            x0, y0, x1, y1,
            outline=COLOR_SELECTION,
            width=2,
            fill="",
        )
        self.info_id = self.canvas.create_text(
            x0 + 4, y0 - 12,
            text=f"{w}×{h}",
            fill=COLOR_SELECTION,
            font=("Courier", 11, "bold"),
            anchor="sw",
        )

    def on_release(self, event):
        x0 = min(self.start_x, event.x)
        y0 = min(self.start_y, event.y)
        x1 = max(self.start_x, event.x)
        y1 = max(self.start_y, event.y)

        if x1 - x0 < 5 or y1 - y0 < 5:
            self.cancel()
            return

        self.overlay.withdraw()
        self.root.after(80, lambda: self._do_capture(x0, y0, x1, y1))

    def _do_capture(self, x0, y0, x1, y1):
        try:
            img = ImageGrab.grab(bbox=(x0, y0, x1, y1), all_screens=True)
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            path = OUTPUT_DIR / f"snap_{ts}.png"
            img.save(path, "PNG")
            self.on_capture(str(path), img.size)
        except Exception as e:
            print(f"[ClaudeSnap] Erro ao capturar: {e}")
        finally:
            self.quit()

    def cancel(self):
        self.quit()

    def quit(self):
        try:
            self.overlay.destroy()
        except Exception:
            pass


class ClaudeSnap:
    """Main app — tray/background listener."""

    def __init__(self):
        self._current_keys = set()
        self._triggered = False
        self._trigger_lock = threading.Lock()
        self._listener = None
        self._setup_tray()

    def _setup_tray(self):
        """Minimal status window (no tray icon needed on Windows)."""
        self.tray = tk.Tk()
        self.tray.title("ClaudeSnap")
        self.tray.resizable(False, False)
        self.tray.geometry("320x160")
        self.tray.configure(bg="#0D0D0D")

        # Center on screen
        sw = self.tray.winfo_screenwidth()
        sh = self.tray.winfo_screenheight()
        self.tray.geometry(f"+{sw//2 - 160}+{sh//2 - 80}")

        self.tray.protocol("WM_DELETE_WINDOW", self.shutdown)

        header = tk.Label(
            self.tray, text="⚡ ClaudeSnap",
            bg="#0D0D0D", fg="#00CFFF",
            font=("Courier New", 16, "bold"),
        )
        header.pack(pady=(18, 4))

        hotkey_text = "'"
        sub = tk.Label(
            self.tray,
            text=f"Hotkey:  {hotkey_text}",
            bg="#0D0D0D", fg="#888888",
            font=("Courier New", 10),
        )
        sub.pack()

        self.status_label = tk.Label(
            self.tray, text="● Aguardando...",
            bg="#0D0D0D", fg="#444444",
            font=("Courier New", 9),
        )
        self.status_label.pack(pady=(12, 0))

        dir_label = tk.Label(
            self.tray,
            text=f"📁 {OUTPUT_DIR}",
            bg="#0D0D0D", fg="#555555",
            font=("Courier New", 7),
            wraplength=300,
        )
        dir_label.pack(pady=(6, 0))

        if HAS_HOTKEY:
            self._start_hotkey_listener()
        else:
            # Fallback: button
            btn = tk.Button(
                self.tray, text="Capturar Agora",
                command=self.trigger_capture,
                bg="#00CFFF", fg="#000000",
                font=("Courier New", 10, "bold"),
                relief="flat", padx=12, pady=4,
            )
            btn.pack(pady=8)

        self.tray.mainloop()

    def _start_hotkey_listener(self):
        def on_press(key):
            try:
                norm = key
                if hasattr(key, 'char') and key.char:
                    norm = keyboard.KeyCode(char=key.char.lower())
                self._current_keys.add(norm)
            except Exception:
                self._current_keys.add(key)

            if self._is_hotkey_active():
                with self._trigger_lock:
                    if not self._triggered:
                        self._triggered = True
                        threading.Thread(target=self.trigger_capture, daemon=True).start()

        def on_release(key):
            to_remove = set()
            for k in self._current_keys:
                if k == key:
                    to_remove.add(k)
            self._current_keys -= to_remove
            if not self._is_hotkey_active():
                self._triggered = False

        self._listener = keyboard.Listener(on_press=on_press, on_release=on_release)
        self._listener.start()

    def _is_hotkey_active(self):
        return any(k == keyboard.KeyCode(char="'") for k in self._current_keys)

    def trigger_capture(self):
        # Schedule on main thread — tkinter is not thread-safe
        self.tray.after(0, self._open_overlay)

    def _open_overlay(self):
        self.set_status("🎯 Selecionando área...", "#00CFFF")
        try:
            SelectionOverlay(self.tray, on_capture=self.on_captured)
        except Exception as e:
            self.set_status(f"Erro: {e}", "#FF4444")

    def on_captured(self, path: str, size: tuple):
        w, h = size
        # Copy to clipboard
        if HAS_CLIPBOARD:
            try:
                pyperclip.copy(path)
                clip_msg = " → copiado!"
            except Exception:
                clip_msg = ""
        else:
            clip_msg = ""

        msg = f"✓ {w}×{h}{clip_msg}"
        self.set_status(msg, "#00FF88")
        print(f"[ClaudeSnap] Salvo: {path} ({w}×{h})")

        # Show toast
        self.tray.after(0, lambda: self._show_toast(path, w, h))
        # Reset status after 4s
        self.tray.after(4000, lambda: self.set_status("● Aguardando...", "#444444"))

    def _show_toast(self, path, w, h):
        toast = tk.Toplevel(self.tray)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        toast.configure(bg="#111111")

        sw = toast.winfo_screenwidth()
        sh = toast.winfo_screenheight()
        tw, th = 360, 70
        toast.geometry(f"{tw}x{th}+{sw - tw - 20}+{sh - th - 60}")

        tk.Label(
            toast,
            text=f"✓  snap_{Path(path).name}",
            bg="#111111", fg="#00FF88",
            font=("Courier New", 10, "bold"),
            anchor="w", padx=12,
        ).pack(fill="x", pady=(12, 0))

        tk.Label(
            toast,
            text=f"   {w}×{h}  •  Path copiado pro clipboard",
            bg="#111111", fg="#666666",
            font=("Courier New", 8),
            anchor="w", padx=12,
        ).pack(fill="x")

        toast.after(3500, toast.destroy)

    def set_status(self, text: str, color: str):
        try:
            self.status_label.config(text=text, fg=color)
        except Exception:
            pass

    def shutdown(self):
        if self._listener:
            self._listener.stop()
        self.tray.destroy()
        sys.exit(0)


if __name__ == "__main__":
    print("[ClaudeSnap] Iniciando...")
    print(f"[ClaudeSnap] Capturas salvas em: {OUTPUT_DIR}")
    print(f"[ClaudeSnap] Hotkey: '")
    app = ClaudeSnap()
