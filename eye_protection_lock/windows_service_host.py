from __future__ import annotations

import threading

from eye_protection_lock.config import load_config
from eye_protection_lock.daemon import EyeProtectionDaemon

try:
    import win32serviceutil
    import win32service
except Exception:
    win32serviceutil = None
    win32service = None


class _BaseServiceFramework:
    def __init__(self, *args, **kwargs):
        return None

    def ReportServiceStatus(self, *args, **kwargs) -> None:
        return None


if win32serviceutil is not None:
    _ServiceFramework = win32serviceutil.ServiceFramework
else:
    _ServiceFramework = _BaseServiceFramework

_active_daemon: EyeProtectionDaemon | None = None
_active_daemon_lock = threading.Lock()


class EyeProtectionWindowsService(_ServiceFramework):
    _svc_name_ = "EyeProtectionLock"
    _svc_display_name_ = "Eye Protection Lock"

    def _report_service_status(self, *, running: bool) -> None:
        if win32service is None:
            return
        status = (
            win32service.SERVICE_RUNNING if running else win32service.SERVICE_STOP_PENDING
        )
        try:
            self.ReportServiceStatus(status)
        except Exception:
            # In tests or on non-Windows builds the SCM status callback may not
            # exist; status reporting must not prevent daemon shutdown.
            return

    def SvcStop(self) -> None:
        self._report_service_status(running=False)
        with _active_daemon_lock:
            daemon = _active_daemon
        if daemon is not None:
            daemon.stop()

    def SvcDoRun(self) -> None:
        self._report_service_status(running=True)
        run_service_daemon()


def run_service_daemon() -> None:
    global _active_daemon
    config = load_config()
    daemon = EyeProtectionDaemon(config)
    with _active_daemon_lock:
        _active_daemon = daemon
    try:
        daemon.run()
    finally:
        with _active_daemon_lock:
            if _active_daemon is daemon:
                _active_daemon = None


if __name__ == "__main__":
    if win32serviceutil is not None:
        win32serviceutil.HandleCommandLine(EyeProtectionWindowsService)
    else:
        run_service_daemon()
