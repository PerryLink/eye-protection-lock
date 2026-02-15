from pathlib import Path

from eye_protection_lock.config import Config, load_config, validate_config


def test_load_config_uses_defaults_when_file_missing() -> None:
    config = load_config()

    assert isinstance(config, Config)
    assert config.interval == 1800
    assert config.duration == 60
    assert config.message == "请休息一下，放松眼睛。"
    assert config.log_level == "INFO"
    assert validate_config(config) is True


def test_load_config_reads_file_and_cli_overrides(monkeypatch, tmp_path: Path) -> None:
    config_dir = tmp_path / ".config" / "eye-protection-lock"
    config_dir.mkdir(parents=True)
    config_file = config_dir / "config.toml"
    config_file.write_text(
        """
[general]
interval = 900
duration = 30
message = "文件消息"
log_level = "debug"
""".strip(),
        encoding="utf-8",
    )

    monkeypatch.setattr("eye_protection_lock.config.get_config_path", lambda: config_file)

    config = load_config({"duration": 120, "message": "CLI 消息"})

    assert config.interval == 900
    assert config.duration == 120
    assert config.message == "CLI 消息"
    assert config.log_level == "DEBUG"


def test_load_config_falls_back_to_defaults_when_toml_is_invalid(
    monkeypatch, tmp_path: Path
) -> None:
    config_dir = tmp_path / ".config" / "eye-protection-lock"
    config_dir.mkdir(parents=True)
    config_file = config_dir / "config.toml"
    config_file.write_text("[general\ninterval = 900", encoding="utf-8")

    monkeypatch.setattr("eye_protection_lock.config.get_config_path", lambda: config_file)

    config = load_config()

    assert config == Config()
