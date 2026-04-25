from __future__ import annotations

import ctypes
import subprocess
import sys
from pathlib import Path

SERVICE_NAME = "EyeProtectionLock"


class WindowsService:
    @staticmethod
    def get_service_command_target() -> str:
        return f'{Path(sys.executable)} -m eye_protection_lock.windows_service_host'

    @staticmethod
    def check_admin() -> bool:
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    @staticmethod
    def _service_command(*parts: str) -> None:
        result = subprocess.run(list(parts), capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise RuntimeError(result.stdout or result.stderr or "service command failed")

    @staticmethod
    def _install() -> None:
        target = WindowsService.get_service_command_target()
        WindowsService._service_command(
            "sc", "create", SERVICE_NAME, "binPath=", target, "start=", "auto"
        )

    @staticmethod
    def _uninstall() -> None:
        WindowsService._service_command("sc", "delete", SERVICE_NAME)

    @staticmethod
    def _start() -> None:
        WindowsService._service_command("sc", "start", SERVICE_NAME)

    @staticmethod
    def _stop() -> None:
        WindowsService._service_command("sc", "stop", SERVICE_NAME)

    @staticmethod
    def _query_status() -> str:
        result = subprocess.run(
            ["sc", "query", SERVICE_NAME],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError("service missing")
        output = result.stdout.upper()
        if "RUNNING" in output:
            return "running"
        return "stopped"

    @classmethod
    def install(cls) -> None:
        if not cls.check_admin():
            raise PermissionError("administrator privileges required")
        cls._install()

    @classmethod
    def uninstall(cls) -> None:
        if not cls.check_admin():
            raise PermissionError("administrator privileges required")
        cls._uninstall()

    @classmethod
    def start(cls) -> None:
        cls._start()

    @classmethod
    def stop(cls) -> None:
        cls._stop()

    @classmethod
    def status(cls) -> str:
        try:
            return cls._query_status()
        except Exception:
            return "not_installed"
