from __future__ import annotations

import tkinter as tk

try:
    from pynput import keyboard
except Exception:
    keyboard = None


class LockScreen:
    HINT_TEXT = "如需紧急中断，可使用系统安全选项或任务管理器结束相关进程。"
    MODIFIER_KEY_NAMES = {
        "ctrl",
        "ctrl_l",
        "ctrl_r",
        "alt",
        "alt_l",
        "alt_r",
        "alt_gr",
        "cmd",
        "cmd_l",
        "cmd_r",
        "shift",
        "shift_l",
        "shift_r",
    }

    def __init__(self, duration: int, message: str):
        self.duration = duration
        self.message = message
        self.remaining = duration
        self.root = None
        self.label = None
        self.hint_label = None
        self.listener = None

    def show(self) -> None:
        self._create_window()
        self._start_keyboard_listener()
        self._update_countdown()
        if self.root is not None and hasattr(self.root, "mainloop"):
            self.root.mainloop()

    def _create_window(self) -> None:
        self.root = self._build_root()
        self._configure_window()
        self.label = self._build_message_label()
        if self.label is not None and hasattr(self.label, "pack"):
            self.label.pack(expand=True)
        self.hint_label = self._build_hint_label()
        if self.hint_label is not None and hasattr(self.hint_label, "pack"):
            self.hint_label.pack(side="bottom", pady=24)

    def _configure_window(self) -> None:
        if self.root is None:
            return
        if hasattr(self.root, "attributes"):
            self.root.attributes("-fullscreen", True)
            self.root.attributes("-topmost", True)
        if hasattr(self.root, "configure"):
            self.root.configure(bg="black")

    def _build_root(self):
        return tk.Tk()

    def _start_keyboard_listener(self) -> None:
        if keyboard is None or not hasattr(keyboard, "Listener"):
            return
        self.listener = keyboard.Listener(on_press=self._on_key_press).start()

    def _on_key_press(self, key) -> bool | None:
        if keyboard is not None and hasattr(keyboard, "Key"):
            for name in self.MODIFIER_KEY_NAMES:
                if getattr(keyboard.Key, name, object()) is key:
                    return None
        return False

    def _build_message_label(self):
        try:
            return tk.Label(
                self.root,
                text=self.message,
                fg="white",
                bg="black",
                font=("Arial", 48),
            )
        except Exception:
            return object()

    def _build_hint_label(self):
        try:
            return tk.Label(
                self.root,
                text=self.HINT_TEXT,
                fg="gray70",
                bg="black",
                font=("Arial", 14),
            )
        except Exception:
            return object()

    def _close(self) -> None:
        if self.listener is not None and hasattr(self.listener, "stop"):
            self.listener.stop()
        if self.root is not None and hasattr(self.root, "destroy"):
            self.root.destroy()

    def _update_countdown(self) -> None:
        if self.remaining > 0:
            self.remaining -= 1
        if self.label is not None and hasattr(self.label, "config"):
            self.label.config(text=f"{self.message}\n{self.remaining}")
        if self.remaining == 0:
            self._close()
            return
        if self.root is not None and hasattr(self.root, "after"):
            self.root.after(1000, self._update_countdown)
