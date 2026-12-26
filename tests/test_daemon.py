from eye_protection_lock.config import Config
from eye_protection_lock.daemon import EyeProtectionDaemon


def test_trigger_lock_uses_config_values(monkeypatch) -> None:
    calls = {}

    class DummyLockScreen:
        def __init__(self, duration: int, message: str):
            calls["duration"] = duration
            calls["message"] = message

        def show(self) -> None:
            calls["shown"] = True

    config = Config(interval=10, duration=60, message="请休息一下，放松眼睛。", log_level="INFO")
    daemon = EyeProtectionDaemon(config)
    monkeypatch.setattr("eye_protection_lock.daemon.LockScreen", DummyLockScreen)

    daemon.trigger_lock()

    assert calls == {"duration": 60, "message": "请休息一下，放松眼睛。", "shown": True}


def test_run_triggers_lock_and_sleeps(monkeypatch) -> None:
    config = Config(interval=10, duration=60, message="请休息一下，放松眼睛。", log_level="INFO")
    daemon = EyeProtectionDaemon(config)
    events: list[object] = []

    def trigger_lock() -> None:
        events.append("lock")

    class DummyStopEvent:
        def clear(self) -> None:
            return None

        def set(self) -> None:
            return None

        def wait(self, seconds: int) -> bool:
            events.append(seconds)
            daemon.running = False
            return False

    daemon.trigger_lock = trigger_lock
    daemon._stop_event = DummyStopEvent()

    daemon.run()

    assert events == ["lock", 10]


def test_get_pid_file_uses_app_dir(monkeypatch, tmp_path) -> None:
    config = Config(interval=10, duration=60, message="请休息一下，放松眼睛。", log_level="INFO")
    daemon = EyeProtectionDaemon(config)

    monkeypatch.setattr("eye_protection_lock.daemon.get_app_dir", lambda: tmp_path)

    assert daemon.get_pid_file() == tmp_path / "eye-protection-lock.pid"


def test_write_pid_file_writes_current_pid(monkeypatch, tmp_path) -> None:
    config = Config(interval=10, duration=60, message="请休息一下，放松眼睛。", log_level="INFO")
    daemon = EyeProtectionDaemon(config)
    pid_file = tmp_path / "eye-protection-lock.pid"

    monkeypatch.setattr("eye_protection_lock.daemon.get_app_dir", lambda: tmp_path)
    monkeypatch.setattr("eye_protection_lock.daemon.os.getpid", lambda: 12345)

    daemon.write_pid_file()

    assert pid_file.read_text(encoding="utf-8") == "12345"


def test_remove_pid_file_deletes_existing_file(monkeypatch, tmp_path) -> None:
    config = Config(interval=10, duration=60, message="请休息一下，放松眼睛。", log_level="INFO")
    daemon = EyeProtectionDaemon(config)
    pid_file = tmp_path / "eye-protection-lock.pid"
    pid_file.write_text("12345", encoding="utf-8")

    monkeypatch.setattr("eye_protection_lock.daemon.get_app_dir", lambda: tmp_path)

    daemon.remove_pid_file()

    assert pid_file.exists() is False


def test_run_writes_pid_file_before_loop(monkeypatch, tmp_path) -> None:
    config = Config(interval=10, duration=60, message="请休息一下，放松眼睛。", log_level="INFO")
    daemon = EyeProtectionDaemon(config)
    events: list[str] = []

    monkeypatch.setattr("eye_protection_lock.daemon.get_app_dir", lambda: tmp_path)
    monkeypatch.setattr("eye_protection_lock.daemon.os.getpid", lambda: 12345)

    def trigger_lock() -> None:
        pid_file = tmp_path / "eye-protection-lock.pid"
        events.append(pid_file.read_text(encoding="utf-8"))
        events.append("lock")

    class DummyStopEvent:
        def clear(self) -> None:
            return None

        def set(self) -> None:
            return None

        def wait(self, seconds: int) -> bool:
            events.append("sleep")
            daemon.running = False
            return False

    daemon.trigger_lock = trigger_lock
    daemon._stop_event = DummyStopEvent()

    daemon.run()

    assert events == ["12345", "lock", "sleep"]


def test_stop_removes_pid_file(monkeypatch, tmp_path) -> None:
    config = Config(interval=10, duration=60, message="请休息一下，放松眼睛。", log_level="INFO")
    daemon = EyeProtectionDaemon(config)
    pid_file = tmp_path / "eye-protection-lock.pid"
    pid_file.write_text("12345", encoding="utf-8")
    terminated = {"pids": []}

    monkeypatch.setattr("eye_protection_lock.daemon.get_app_dir", lambda: tmp_path)
    monkeypatch.setattr(
        "eye_protection_lock.daemon._terminate_process",
        lambda pid: terminated["pids"].append(pid),
    )
    daemon.running = True

    daemon.stop()

    assert daemon.running is False
    assert terminated["pids"] == [12345]
    assert pid_file.exists() is False


def test_run_removes_pid_file_when_trigger_lock_fails(monkeypatch, tmp_path) -> None:
    config = Config(interval=10, duration=60, message="请休息一下，放松眼睛。", log_level="INFO")
    daemon = EyeProtectionDaemon(config)
    pid_file = tmp_path / "eye-protection-lock.pid"

    monkeypatch.setattr("eye_protection_lock.daemon.get_app_dir", lambda: tmp_path)
    monkeypatch.setattr("eye_protection_lock.daemon.os.getpid", lambda: 12345)

    def trigger_lock() -> None:
        raise RuntimeError("boom")

    daemon.trigger_lock = trigger_lock

    try:
        daemon.run()
    except RuntimeError:
        pass

    assert pid_file.exists() is False
