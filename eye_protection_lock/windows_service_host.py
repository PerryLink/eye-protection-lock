from __future__ import annotations

from eye_protection_lock.config import load_config
from eye_protection_lock.daemon import EyeProtectionDaemon

try:
    import win32serviceutil
except Exception:
    win32serviceutil = None


class _BaseServiceFramework:
    def __init__(self, *args, **kwargs):
        return None


if win32serviceutil is not None:
    _ServiceFramework = win32serviceutil.ServiceFramework
else:
    _ServiceFramework = _BaseServiceFramework


class EyeProtectionWindowsService(_ServiceFramework):
    _svc_name_ = "EyeProtectionLock"
    _svc_display_name_ = "Eye Protection Lock"

    def SvcDoRun(self) -> None:
        run_service_daemon()


def run_service_daemon() -> None:
    config = load_config()
    daemon = EyeProtectionDaemon(config)
    daemon.run()


if __name__ == "__main__":
    run_service_daemon()
