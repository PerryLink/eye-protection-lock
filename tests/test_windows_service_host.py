from eye_protection_lock.service_windows import WindowsService
from eye_protection_lock.windows_service_host import run_service_daemon


def test_run_service_daemon_runs_eye_protection_daemon(monkeypatch) -> None:
    called = {"run": False}

    class DummyDaemon:
        def __init__(self, config):
            called["config"] = config

        def run(self) -> None:
            called["run"] = True

    monkeypatch.setattr("eye_protection_lock.windows_service_host.EyeProtectionDaemon", DummyDaemon)
    monkeypatch.setattr(
        "eye_protection_lock.windows_service_host.load_config",
        lambda: object(),
    )

    run_service_daemon()

    assert called["run"] is True


def test_service_command_target_points_to_windows_service_host() -> None:
    target = WindowsService.get_service_command_target()

    assert target.endswith("-m eye_protection_lock.windows_service_host")


def test_service_class_main_calls_run_service_daemon(monkeypatch) -> None:
    from eye_protection_lock.windows_service_host import EyeProtectionWindowsService

    called = {"run": False}

    monkeypatch.setattr(
        "eye_protection_lock.windows_service_host.run_service_daemon",
        lambda: called.__setitem__("run", True),
    )

    service = object.__new__(EyeProtectionWindowsService)
    service.SvcDoRun()

    assert called["run"] is True


def test_service_class_exposes_expected_service_name() -> None:
    from eye_protection_lock.windows_service_host import EyeProtectionWindowsService

    assert EyeProtectionWindowsService._svc_name_ == "EyeProtectionLock"


def test_svc_stop_stops_active_daemon(monkeypatch) -> None:
    from eye_protection_lock import windows_service_host

    stopped = {"called": False}

    class DummyDaemon:
        def stop(self) -> None:
            stopped["called"] = True

    monkeypatch.setattr(windows_service_host, "_active_daemon", DummyDaemon())
    service = object.__new__(windows_service_host.EyeProtectionWindowsService)

    service.SvcStop()

    assert stopped["called"] is True
