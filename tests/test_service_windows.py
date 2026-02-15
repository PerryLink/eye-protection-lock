import pytest

from eye_protection_lock.service_windows import WindowsService


def test_check_admin_returns_false_when_shell_check_fails(monkeypatch) -> None:
    class DummyShell32:
        @staticmethod
        def IsUserAnAdmin() -> int:
            raise OSError("denied")

    class DummyCtypes:
        windll = type("DummyWindll", (), {"shell32": DummyShell32})()

    monkeypatch.setattr("eye_protection_lock.service_windows.ctypes", DummyCtypes)

    assert WindowsService.check_admin() is False


def test_query_status_returns_running_for_zero_exit(monkeypatch) -> None:
    class DummyResult:
        returncode = 0
        stdout = "STATE              : 4  RUNNING"

    monkeypatch.setattr(
        "eye_protection_lock.service_windows.subprocess.run",
        lambda *args, **kwargs: DummyResult(),
    )

    assert WindowsService._query_status() == "running"


def test_status_returns_not_installed_when_query_fails(monkeypatch) -> None:
    monkeypatch.setattr(
        WindowsService,
        "_query_status",
        staticmethod(lambda: (_ for _ in ()).throw(RuntimeError("missing"))),
    )

    assert WindowsService.status() == "not_installed"


def test_status_returns_query_result_when_available(monkeypatch) -> None:
    monkeypatch.setattr(WindowsService, "_query_status", staticmethod(lambda: "running"))

    assert WindowsService.status() == "running"


def test_install_raises_permission_error_without_admin(monkeypatch) -> None:
    monkeypatch.setattr(WindowsService, "check_admin", staticmethod(lambda: False))

    with pytest.raises(PermissionError, match="administrator"):
        WindowsService.install()


def test_install_calls_internal_install(monkeypatch) -> None:
    called = {"install": False}

    monkeypatch.setattr(WindowsService, "check_admin", staticmethod(lambda: True))
    monkeypatch.setattr(
        WindowsService,
        "_install",
        staticmethod(lambda: called.__setitem__("install", True)),
        raising=False,
    )

    WindowsService.install()

    assert called["install"] is True


def test_get_service_command_target_uses_python_module_entry() -> None:
    target = WindowsService.get_service_command_target()

    assert target.endswith("-m eye_protection_lock.windows_service_host")


def test_install_calls_sc_create(monkeypatch) -> None:
    calls = []

    class DummyResult:
        returncode = 0
        stdout = "ok"
        stderr = ""

    monkeypatch.setattr(WindowsService, "check_admin", staticmethod(lambda: True))
    monkeypatch.setattr(
        "eye_protection_lock.service_windows.subprocess.run",
        lambda args, **kwargs: calls.append(args) or DummyResult(),
    )

    WindowsService.install()

    assert calls[0][:3] == ["sc", "create", "EyeProtectionLock"]
    assert calls[0][3] == "binPath="
    assert calls[0][4].endswith("-m eye_protection_lock.windows_service_host")


def test_uninstall_calls_internal_uninstall(monkeypatch) -> None:
    called = {"uninstall": False}

    monkeypatch.setattr(WindowsService, "check_admin", staticmethod(lambda: True))
    monkeypatch.setattr(
        WindowsService,
        "_uninstall",
        staticmethod(lambda: called.__setitem__("uninstall", True)),
        raising=False,
    )

    WindowsService.uninstall()

    assert called["uninstall"] is True


def test_start_calls_internal_start(monkeypatch) -> None:
    called = {"start": False}

    monkeypatch.setattr(
        WindowsService,
        "_start",
        staticmethod(lambda: called.__setitem__("start", True)),
        raising=False,
    )

    WindowsService.start()

    assert called["start"] is True


def test_stop_calls_internal_stop(monkeypatch) -> None:
    called = {"stop": False}

    monkeypatch.setattr(
        WindowsService,
        "_stop",
        staticmethod(lambda: called.__setitem__("stop", True)),
        raising=False,
    )

    WindowsService.stop()

    assert called["stop"] is True
