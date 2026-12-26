from __future__ import annotations

import os
import signal
import threading
from pathlib import Path

from eye_protection_lock.config import Config
from eye_protection_lock.locker import LockScreen
from eye_protection_lock.utils import get_app_dir


def _terminate_process(pid: int) -> None:
    """Terminate a background daemon process by PID."""
    if pid <= 0 or pid == os.getpid():
        return
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        return


class EyeProtectionDaemon:
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self._stop_event = threading.Event()

    def get_pid_file(self) -> Path:
        return get_app_dir() / "eye-protection-lock.pid"

    def write_pid_file(self) -> None:
        self.get_pid_file().write_text(str(os.getpid()), encoding="utf-8")

    def remove_pid_file(self) -> None:
        pid_file = self.get_pid_file()
        if pid_file.exists():
            pid_file.unlink()

    def run(self) -> None:
        self.write_pid_file()
        self.running = True
        self._stop_event.clear()
        try:
            while self.running:
                self.trigger_lock()
                if self._stop_event.wait(self.config.interval):
                    break
        finally:
            self.running = False
            self.remove_pid_file()

    def stop(self) -> None:
        self.running = False
        self._stop_event.set()
        try:
            pid = int(self.get_pid_file().read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            pid = None
        if pid is not None:
            _terminate_process(pid)
        self.remove_pid_file()

    def trigger_lock(self) -> None:
        lock_screen = LockScreen(self.config.duration, self.config.message)
        lock_screen.show()
