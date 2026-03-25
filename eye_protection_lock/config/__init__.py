from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Optional

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib


@dataclass
class Config:
    interval: int = 1800
    duration: int = 60
    message: str = "请休息一下，放松眼睛。"
    log_level: str = "INFO"


def get_config_path() -> Path:
    return Path.home() / ".config" / "eye-protection-lock" / "config.toml"


def validate_config(config: Config) -> bool:
    return (
        config.interval > 0
        and config.duration > 0
        and bool(config.message.strip())
        and config.log_level in {"DEBUG", "INFO", "WARNING", "ERROR"}
    )


def _read_config_file(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        with path.open("rb") as file:
            return tomllib.load(file)
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def load_config(cli_args: Optional[Mapping[str, Any]] = None) -> Config:
    cli_args = dict(cli_args or {})
    raw = _read_config_file(get_config_path())
    general = raw.get("general", {}) if isinstance(raw, dict) else {}

    config = Config(
        interval=int(general.get("interval", Config.interval)),
        duration=int(general.get("duration", Config.duration)),
        message=str(general.get("message", Config.message)),
        log_level=str(general.get("log_level", Config.log_level)).upper(),
    )

    for field in ("interval", "duration", "message", "log_level"):
        if field in cli_args and cli_args[field] is not None:
            setattr(config, field, cli_args[field])

    if isinstance(config.log_level, str):
        config.log_level = config.log_level.upper()

    if not validate_config(config):
        return Config()
    return config
