from click.testing import CliRunner

from eye_protection_lock.cli import main
from eye_protection_lock.locker import LockScreen


def test_lock_now_command_invokes_lock_screen(monkeypatch) -> None:
    called = {}

    class DummyLockScreen:
        def __init__(self, duration: int, message: str):
            called["duration"] = duration
            called["message"] = message

        def show(self) -> None:
            called["shown"] = True

    monkeypatch.setattr("eye_protection_lock.cli.LockScreen", DummyLockScreen, raising=False)

    runner = CliRunner()
    result = runner.invoke(main, ["lock-now", "--duration", "15", "--message", "测试消息"])

    assert result.exit_code == 0
    assert called == {"duration": 15, "message": "测试消息", "shown": True}


def test_update_countdown_decrements_remaining_by_one() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")

    lock_screen._update_countdown()

    assert lock_screen.remaining == 4


def test_update_countdown_updates_label_text() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    configured: list[str] = []

    class DummyLabel:
        def config(self, **kwargs) -> None:
            configured.append(kwargs["text"])

    lock_screen.label = DummyLabel()
    lock_screen._update_countdown()

    assert configured[-1] == "请休息一下，放松眼睛。\n4"


def test_update_countdown_schedules_next_tick() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    scheduled: list[tuple[int, object]] = []

    class DummyRoot:
        def after(self, delay: int, callback) -> None:
            scheduled.append((delay, callback))

    class DummyLabel:
        def config(self, **kwargs) -> None:
            return None

    lock_screen.root = DummyRoot()
    lock_screen.label = DummyLabel()
    lock_screen._update_countdown()

    assert scheduled[0][0] == 1000
    assert scheduled[0][1] == lock_screen._update_countdown


def test_update_countdown_does_not_schedule_after_close() -> None:
    lock_screen = LockScreen(duration=1, message="请休息一下，放松眼睛。")
    scheduled: list[tuple[int, object]] = []

    class DummyRoot:
        def after(self, delay: int, callback) -> None:
            scheduled.append((delay, callback))

        def destroy(self) -> None:
            return None

    class DummyLabel:
        def config(self, **kwargs) -> None:
            return None

    lock_screen.root = DummyRoot()
    lock_screen.label = DummyLabel()
    lock_screen._update_countdown()

    assert scheduled == []


def test_update_countdown_stops_at_zero() -> None:
    lock_screen = LockScreen(duration=1, message="请休息一下，放松眼睛。")
    lock_screen.remaining = 0

    lock_screen._update_countdown()

    assert lock_screen.remaining == 0


def test_update_countdown_closes_when_remaining_reaches_zero() -> None:
    lock_screen = LockScreen(duration=1, message="请休息一下，放松眼睛。")
    closed = {"called": False}

    def close() -> None:
        closed["called"] = True

    lock_screen._close = close
    lock_screen._update_countdown()

    assert lock_screen.remaining == 0
    assert closed["called"] is True


def test_close_destroys_root() -> None:
    lock_screen = LockScreen(duration=1, message="请休息一下，放松眼睛。")
    destroyed = {"called": False}

    class DummyRoot:
        def destroy(self) -> None:
            destroyed["called"] = True

    lock_screen.root = DummyRoot()
    lock_screen._close()

    assert destroyed["called"] is True


def test_close_stops_keyboard_listener() -> None:
    lock_screen = LockScreen(duration=1, message="请休息一下，放松眼睛。")
    stopped = {"called": False}

    class DummyListener:
        def stop(self) -> None:
            stopped["called"] = True

    lock_screen.listener = DummyListener()
    lock_screen._close()

    assert stopped["called"] is True


def test_show_creates_window() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    created = {"called": False}

    def create_window() -> None:
        created["called"] = True

    lock_screen._create_window = create_window
    lock_screen.show()

    assert created["called"] is True


def test_show_starts_countdown_without_real_window_loop() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    started = {"called": False}

    class DummyRoot:
        def mainloop(self) -> None:
            return None

    def create_window() -> None:
        lock_screen.root = DummyRoot()

    def update_countdown() -> None:
        started["called"] = True

    def start_keyboard_listener() -> None:
        return None

    lock_screen._create_window = create_window
    lock_screen._update_countdown = update_countdown
    lock_screen._start_keyboard_listener = start_keyboard_listener
    lock_screen.show()

    assert started["called"] is True


def test_show_enters_mainloop() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    entered = {"called": False}

    class DummyRoot:
        def mainloop(self) -> None:
            entered["called"] = True

    def create_window() -> None:
        lock_screen.root = DummyRoot()

    def update_countdown() -> None:
        return None

    def start_keyboard_listener() -> None:
        return None

    lock_screen._create_window = create_window
    lock_screen._update_countdown = update_countdown
    lock_screen._start_keyboard_listener = start_keyboard_listener
    lock_screen.show()

    assert entered["called"] is True


def test_show_starts_keyboard_listener() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    started = {"called": False}

    class DummyRoot:
        def mainloop(self) -> None:
            return None

    def create_window() -> None:
        lock_screen.root = DummyRoot()

    def update_countdown() -> None:
        return None

    def start_keyboard_listener() -> None:
        started["called"] = True

    lock_screen._create_window = create_window
    lock_screen._update_countdown = update_countdown
    lock_screen._start_keyboard_listener = start_keyboard_listener
    lock_screen.show()

    assert started["called"] is True


def test_start_keyboard_listener_starts_listener(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    events: list[str] = []
    captured: dict[str, object] = {}
    listener = object()

    class DummyKeyboardModule:
        @staticmethod
        def Listener(on_press=None, suppress=False):
            captured["suppress"] = suppress

            class DummyListener:
                def start(self_inner) -> object:
                    events.append("started")
                    return listener

            return DummyListener()

    monkeypatch.setattr("eye_protection_lock.locker.keyboard", DummyKeyboardModule)

    lock_screen._start_keyboard_listener()

    assert events == ["started"]
    assert captured["suppress"] is True


def test_start_keyboard_listener_uses_on_press_handler(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    captured: dict[str, object] = {}

    class DummyKeyboardModule:
        @staticmethod
        def Listener(on_press=None, suppress=False):
            captured["on_press"] = on_press

            class DummyListener:
                def start(self_inner) -> object:
                    return object()

            return DummyListener()

    monkeypatch.setattr("eye_protection_lock.locker.keyboard", DummyKeyboardModule)

    lock_screen._start_keyboard_listener()

    assert captured["on_press"] == lock_screen._on_key_press


def test_on_key_press_keeps_listener_alive_for_regular_keys() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")

    assert lock_screen._on_key_press("a") is True


def test_on_key_press_keeps_listener_alive_for_modifier_keys(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")

    class DummyKey:
        ctrl_l = object()

    class DummyKeyboard:
        pass

    DummyKeyboard.Key = DummyKey
    monkeypatch.setattr("eye_protection_lock.locker.keyboard", DummyKeyboard)

    assert lock_screen._on_key_press(DummyKeyboard.Key.ctrl_l) is True


def test_create_window_stores_root_object() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    root = object()

    def build_root() -> object:
        return root

    def configure_window() -> None:
        return None

    def build_label() -> object:
        return object()

    lock_screen._build_root = build_root
    lock_screen._configure_window = configure_window
    lock_screen._build_message_label = build_label
    lock_screen._create_window()

    assert lock_screen.root is root


def test_create_window_uses_build_root() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    root = object()
    called = {"called": False}

    def build_root() -> object:
        called["called"] = True
        return root

    lock_screen._build_root = build_root
    lock_screen._create_window()

    assert called["called"] is True
    assert lock_screen.root is root


def test_build_root_uses_tk_factory(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    root = object()

    class DummyTkModule:
        @staticmethod
        def Tk() -> object:
            return root

    monkeypatch.setattr("eye_protection_lock.locker.tk", DummyTkModule)

    assert lock_screen._build_root() is root


def test_create_window_configures_root() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    configured = {"called": False}
    root = object()

    def build_root() -> object:
        return root

    def configure_window() -> None:
        configured["called"] = True

    lock_screen._build_root = build_root
    lock_screen._configure_window = configure_window
    lock_screen._create_window()

    assert lock_screen.root is root
    assert configured["called"] is True


def test_configure_window_sets_fullscreen() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    calls: list[tuple[str, bool]] = []

    class DummyRoot:
        def attributes(self, name: str, value: bool) -> None:
            calls.append((name, value))

    lock_screen.root = DummyRoot()
    lock_screen._configure_window()

    assert ("-fullscreen", True) in calls


def test_configure_window_sets_topmost() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    calls: list[tuple[str, bool]] = []

    class DummyRoot:
        def attributes(self, name: str, value: bool) -> None:
            calls.append((name, value))

    lock_screen.root = DummyRoot()
    lock_screen._configure_window()

    assert ("-topmost", True) in calls


def test_configure_window_sets_black_background() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    backgrounds: list[str] = []

    class DummyRoot:
        def attributes(self, name: str, value: bool) -> None:
            return None

        def configure(self, **kwargs) -> None:
            backgrounds.append(kwargs["bg"])

    lock_screen.root = DummyRoot()
    lock_screen._configure_window()

    assert "black" in backgrounds


def test_create_window_builds_message_label() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    label = object()
    root = object()
    built = {"called": False}

    def build_root() -> object:
        return root

    def configure_window() -> None:
        return None

    def build_label() -> object:
        built["called"] = True
        return label

    lock_screen._build_root = build_root
    lock_screen._configure_window = configure_window
    lock_screen._build_message_label = build_label
    lock_screen._create_window()

    assert built["called"] is True
    assert lock_screen.label is label


def test_create_window_builds_hint_label() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    root = object()
    built = {"hint": False}

    def build_root() -> object:
        return root

    def configure_window() -> None:
        return None

    def build_label() -> object:
        return object()

    def build_hint_label() -> object:
        built["hint"] = True
        return object()

    lock_screen._build_root = build_root
    lock_screen._configure_window = configure_window
    lock_screen._build_message_label = build_label
    lock_screen._build_hint_label = build_hint_label
    lock_screen._create_window()

    assert built["hint"] is True


def test_create_window_packs_message_label() -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    packed: list[dict[str, object]] = []

    class DummyLabel:
        def pack(self, **kwargs) -> None:
            packed.append(kwargs)

    def build_root() -> object:
        return object()

    def configure_window() -> None:
        return None

    def build_label() -> DummyLabel:
        return DummyLabel()

    lock_screen._build_root = build_root
    lock_screen._configure_window = configure_window
    lock_screen._build_message_label = build_label
    lock_screen._create_window()

    assert packed[-1] == {"expand": True}


def test_build_message_label_uses_message_text(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    lock_screen.root = object()
    captured: dict[str, object] = {}
    label = object()

    class DummyTkModule:
        @staticmethod
        def Label(root: object, **kwargs) -> object:
            captured["root"] = root
            captured.update(kwargs)
            return label

    monkeypatch.setattr("eye_protection_lock.locker.tk", DummyTkModule)

    assert lock_screen._build_message_label() is label
    assert captured["root"] is lock_screen.root
    assert captured["text"] == "请休息一下，放松眼睛。"


def test_build_message_label_uses_white_text(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    lock_screen.root = object()
    captured: dict[str, object] = {}

    class DummyTkModule:
        @staticmethod
        def Label(root: object, **kwargs) -> object:
            captured.update(kwargs)
            return object()

    monkeypatch.setattr("eye_protection_lock.locker.tk", DummyTkModule)

    lock_screen._build_message_label()

    assert captured["fg"] == "white"


def test_build_message_label_uses_black_background(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    lock_screen.root = object()
    captured: dict[str, object] = {}

    class DummyTkModule:
        @staticmethod
        def Label(root: object, **kwargs) -> object:
            captured.update(kwargs)
            return object()

    monkeypatch.setattr("eye_protection_lock.locker.tk", DummyTkModule)

    lock_screen._build_message_label()

    assert captured["bg"] == "black"


def test_build_message_label_uses_large_font(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    lock_screen.root = object()
    captured: dict[str, object] = {}

    class DummyTkModule:
        @staticmethod
        def Label(root: object, **kwargs) -> object:
            captured.update(kwargs)
            return object()

    monkeypatch.setattr("eye_protection_lock.locker.tk", DummyTkModule)

    lock_screen._build_message_label()

    assert captured["font"] == ("Arial", 48)


def test_build_hint_label_uses_low_contrast_style(monkeypatch) -> None:
    lock_screen = LockScreen(duration=5, message="请休息一下，放松眼睛。")
    lock_screen.root = object()
    captured: dict[str, object] = {}

    class DummyTkModule:
        @staticmethod
        def Label(root: object, **kwargs) -> object:
            captured.update(kwargs)
            return object()

    monkeypatch.setattr("eye_protection_lock.locker.tk", DummyTkModule)

    lock_screen._build_hint_label()

    assert captured["fg"] == "gray70"
    assert "任务管理器" in captured["text"]
