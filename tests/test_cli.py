from click.testing import CliRunner

import eye_protection_lock.cli as cli
from eye_protection_lock.cli import main


def test_cli_help_lists_commands() -> None:
    runner = CliRunner()

    result = runner.invoke(main, ["--help"])

    assert result.exit_code == 0
    assert "lock-now" in result.output
    assert "start" in result.output
    assert "stop" in result.output
    assert "status" in result.output
    assert "install" in result.output
    assert "uninstall" in result.output


def test_start_command_spawns_background_process(monkeypatch) -> None:
    calls = []

    class DummyDaemon:
        def __init__(self, config):
            self.config = config

        def get_pid_file(self):
            from pathlib import Path

            return Path("missing.pid")

        def run(self) -> None:
            raise AssertionError("start command should not call run directly")

    class DummySubprocess:
        DETACHED_PROCESS = 8

        @staticmethod
        def Popen(args, **kwargs):
            calls.append((args, kwargs))

            class DummyProcess:
                pid = 123

            return DummyProcess()

    monkeypatch.setattr("eye_protection_lock.cli.EyeProtectionDaemon", DummyDaemon, raising=False)
    monkeypatch.setattr(cli, "subprocess", DummySubprocess, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["start"])

    assert result.exit_code == 0
    assert result.output == "started\n"
    assert calls == [([cli.sys.executable, "-m", "eye_protection_lock", "daemon-run"], {"creationflags": 8})]


def test_start_command_reports_running_when_pid_exists(monkeypatch, tmp_path) -> None:
    pid_file = tmp_path / "eye-protection-lock.pid"
    pid_file.write_text("123", encoding="utf-8")
    calls = []

    class DummyDaemon:
        def __init__(self, config):
            return None

        def get_pid_file(self):
            return pid_file

    class DummySubprocess:
        @staticmethod
        def Popen(*args, **kwargs):
            calls.append((args, kwargs))
            return object()

    monkeypatch.setattr("eye_protection_lock.cli.EyeProtectionDaemon", DummyDaemon, raising=False)
    monkeypatch.setattr(cli, "subprocess", DummySubprocess, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["start"])

    assert result.exit_code == 0
    assert result.output == "running\n"
    assert calls == []


def test_daemon_run_command_runs_daemon(monkeypatch) -> None:
    called = {"run": False}

    class DummyDaemon:
        def __init__(self, config):
            return None

        def run(self) -> None:
            called["run"] = True

    monkeypatch.setattr("eye_protection_lock.cli.EyeProtectionDaemon", DummyDaemon, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["daemon-run"])

    assert result.exit_code == 0
    assert called["run"] is True


def test_status_command_reports_running_when_pid_file_exists(monkeypatch, tmp_path) -> None:
    pid_file = tmp_path / "eye-protection-lock.pid"
    pid_file.write_text("12345", encoding="utf-8")

    class DummyDaemon:
        def __init__(self, config):
            return None

        def get_pid_file(self):
            return pid_file

    monkeypatch.setattr("eye_protection_lock.cli.EyeProtectionDaemon", DummyDaemon, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["status"])

    assert result.exit_code == 0
    assert "running" in result.output


def test_stop_command_stops_daemon(monkeypatch) -> None:
    called = {"stop": False}

    class DummyDaemon:
        def __init__(self, config):
            return None

        def stop(self) -> None:
            called["stop"] = True

    monkeypatch.setattr("eye_protection_lock.cli.EyeProtectionDaemon", DummyDaemon, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["stop"])

    assert result.exit_code == 0
    assert called["stop"] is True


def test_status_command_reports_service_state_when_requested(monkeypatch) -> None:
    class DummyDaemon:
        def __init__(self, config):
            return None

        def get_pid_file(self):
            from pathlib import Path

            return Path("missing.pid")

    class DummyWindowsService:
        @staticmethod
        def status() -> str:
            return "running"

    monkeypatch.setattr("eye_protection_lock.cli.EyeProtectionDaemon", DummyDaemon, raising=False)
    monkeypatch.setattr("eye_protection_lock.cli.WindowsService", DummyWindowsService, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["status"])

    assert result.exit_code == 0
    assert "running" in result.output


def test_status_command_reports_not_installed_when_pid_file_missing(monkeypatch, tmp_path) -> None:
    pid_file = tmp_path / "eye-protection-lock.pid"

    class DummyDaemon:
        def __init__(self, config):
            return None

        def get_pid_file(self):
            return pid_file

    monkeypatch.setattr("eye_protection_lock.cli.EyeProtectionDaemon", DummyDaemon, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["status"])

    assert result.exit_code == 0
    assert "not_installed" in result.output


def test_install_command_shows_permission_error(monkeypatch) -> None:
    class DummyWindowsService:
        @staticmethod
        def install() -> None:
            raise PermissionError("administrator privileges required")

    monkeypatch.setattr("eye_protection_lock.cli.WindowsService", DummyWindowsService, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["install"])

    assert result.exit_code != 0
    assert "administrator privileges required" in result.output


def test_install_command_calls_windows_service(monkeypatch) -> None:
    called = {"install": False}

    class DummyWindowsService:
        @staticmethod
        def install() -> None:
            called["install"] = True

    monkeypatch.setattr("eye_protection_lock.cli.WindowsService", DummyWindowsService, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["install"])

    assert result.exit_code == 0
    assert called["install"] is True


def test_uninstall_command_calls_windows_service(monkeypatch) -> None:
    called = {"uninstall": False}

    class DummyWindowsService:
        @staticmethod
        def uninstall() -> None:
            called["uninstall"] = True

    monkeypatch.setattr("eye_protection_lock.cli.WindowsService", DummyWindowsService, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["uninstall"])

    assert result.exit_code == 0
    assert called["uninstall"] is True
