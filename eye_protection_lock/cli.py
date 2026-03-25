from __future__ import annotations

import subprocess
import sys

import click

from eye_protection_lock.config import load_config
from eye_protection_lock.daemon import EyeProtectionDaemon
from eye_protection_lock.locker import LockScreen
from eye_protection_lock.service_windows import WindowsService


@click.group()
@click.version_option()
def main() -> None:
    """Eye Protection Lock CLI."""


@main.command("lock-now")
@click.option("--duration", type=int, default=None)
@click.option("--message", type=str, default=None)
def lock_now(duration: int | None, message: str | None) -> None:
    config = load_config({"duration": duration, "message": message})
    lock_screen = LockScreen(config.duration, config.message)
    lock_screen.show()


@main.command("daemon-run", hidden=True)
def daemon_run() -> None:
    config = load_config()
    daemon = EyeProtectionDaemon(config)
    daemon.run()


@main.command()
def start() -> None:
    config = load_config()
    daemon = EyeProtectionDaemon(config)
    if daemon.get_pid_file().exists():
        click.echo("running")
        return
    subprocess.Popen(
        [sys.executable, "-m", "eye_protection_lock", "daemon-run"],
        creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
    )
    click.echo("started")


@main.command()
def stop() -> None:
    config = load_config()
    daemon = EyeProtectionDaemon(config)
    daemon.stop()


@main.command()
def status() -> None:
    config = load_config()
    daemon = EyeProtectionDaemon(config)
    if daemon.get_pid_file().exists():
        click.echo("running")
        return
    click.echo(WindowsService.status())


@main.command()
def install() -> None:
    try:
        WindowsService.install()
    except PermissionError as exc:
        raise click.ClickException(str(exc))


@main.command()
def uninstall() -> None:
    try:
        WindowsService.uninstall()
    except PermissionError as exc:
        raise click.ClickException(str(exc))
