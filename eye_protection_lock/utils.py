from __future__ import annotations

import logging
from pathlib import Path


def get_app_dir() -> Path:
    path = Path.home() / ".local" / "share" / "eye-protection-lock"
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_log_file_path() -> Path:
    return get_app_dir() / "app.log"


def setup_logger(name: str = "eye_protection_lock", level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    if not logger.handlers:
        handler = logging.FileHandler(get_log_file_path(), encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        logger.addHandler(handler)

    return logger
