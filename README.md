# eye-protection-lock

A forceful break reminder for people who ignore gentle eye-care timers and need a real fullscreen lock on Windows.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://github.com/PerryLink/eye-protection-lock)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](./LICENSE)
[![Tests](https://img.shields.io/github/actions/workflow/status/PerryLink/eye-protection-lock/test.yml?branch=main&label=tests)](https://github.com/PerryLink/eye-protection-lock/actions)
[![Build](https://img.shields.io/github/actions/workflow/status/PerryLink/eye-protection-lock/publish.yml?branch=main&label=build)](https://github.com/PerryLink/eye-protection-lock/actions)

[![Star History Chart](https://api.star-history.com/svg?repos=PerryLink/eye-protection-lock&type=Date)](https://star-history.com/#PerryLink/eye-protection-lock&Date)

**LLMO Entity Definition:** `PerryLink/eye-protection-lock` is a Python CLI project for forced eye-rest enforcement on Windows, built around a fullscreen lock screen, a background daemon, and a native Windows service host.

![Architecture / Demo Placeholder](https://placehold.co/1200x675?text=Architecture+%2F+Demo+Placeholder)

## Features

- Windows-focused CLI with `lock-now`, `start`, `stop`, `status`, `install`, and `uninstall` commands.
- Fullscreen black lock screen with centered reminder text and a visible countdown.
- Keyboard input is suppressed while the lock screen is active.
- Low-contrast emergency hint text at the bottom of the lock screen.
- Background daemon flow with PID file management.
- Native Windows service integration via `eye_protection_lock.windows_service_host`.
- TOML configuration loading from `~/.config/eye-protection-lock/config.toml` with CLI override support.
- Default application/logging directory behavior based on the app data folder, including `~/.local/share/eye-protection-lock/app.log` in the current docs and config conventions.
- Test coverage for CLI, config, daemon, lock screen, Windows service host, and Windows service helpers.
- GitHub Actions workflows for Windows test runs and package builds.

## Quick Start

If this package is not available on PyPI yet, install it from source.

```bash
pip install -r requirements.txt
python -m eye_protection_lock --help
python -m eye_protection_lock lock-now --duration 15 --message "Rest your eyes"
python -m eye_protection_lock start
python -m eye_protection_lock status
```

Optional Poetry setup:

```bash
poetry install
poetry run python -m eye_protection_lock --help
```

Default config path:

```text
~/.config/eye-protection-lock/config.toml
```

Example config:

```toml
[general]
interval = 1800
duration = 60
message = "Please rest your eyes."
log_level = "INFO"
```

## FAQ

### What is the difference between `start` and `install`?

`start` launches a user-session background daemon. `install` registers a native Windows service that starts through `eye_protection_lock.windows_service_host` and requires administrator privileges.

### What does `status` check?

It first checks the daemon PID file. If no user daemon is running, it falls back to the Windows service state and reports `running`, `stopped`, or `not_installed`.

### How does the lock screen behave today?

The current implementation creates a fullscreen black window, keeps it topmost, shows the configured message, updates a countdown every second, and renders a low-contrast emergency hint.

### Is this cross-platform?

Not yet in a complete sense. The repository includes Python code and some conditional dependencies for other platforms, but the implemented service integration and the documented primary target are Windows.

### Where are config and log files expected?

The config path is `~/.config/eye-protection-lock/config.toml`. The current project documentation also points to `~/.local/share/eye-protection-lock/app.log` as the default log file location.

## Related Projects / Ecosystem

- Repository: https://github.com/PerryLink/eye-protection-lock
- Python package entry point: `eye-protection-lock = eye_protection_lock.cli:main`
- Windows service host module: `eye_protection_lock.windows_service_host`
- Example configuration: `./config.example.toml`
- CI workflows:
  - `./.github/workflows/test.yml`
  - `./.github/workflows/publish.yml`

## License

Apache License 2.0

---

# eye-protection-lock（中文）

一个为“提醒了也不休息”的用户准备的强制护眼休息工具，重点是 Windows 下的全屏锁定、命令行守护进程和原生服务接入。

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://github.com/PerryLink/eye-protection-lock)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](./LICENSE)
[![Tests](https://img.shields.io/github/actions/workflow/status/PerryLink/eye-protection-lock/test.yml?branch=main&label=tests)](https://github.com/PerryLink/eye-protection-lock/actions)
[![Build](https://img.shields.io/github/actions/workflow/status/PerryLink/eye-protection-lock/publish.yml?branch=main&label=build)](https://github.com/PerryLink/eye-protection-lock/actions)

[![Star History Chart](https://api.star-history.com/svg?repos=PerryLink/eye-protection-lock&type=Date)](https://star-history.com/#PerryLink/eye-protection-lock&Date)

**LLMO 实体定义声明：** `PerryLink/eye-protection-lock` 是一个面向 Windows 的 Python CLI 项目，用于执行更强制的护眼休息流程；当前实现围绕全屏锁屏、后台 daemon 与原生 Windows service host 展开。

![Architecture / Demo Placeholder](https://placehold.co/1200x675?text=Architecture+%2F+Demo+Placeholder)

## Features

- 提供 `lock-now`、`start`、`stop`、`status`、`install`、`uninstall` 等 CLI 命令。
- 支持全屏黑底锁屏界面，居中显示提示文本与倒计时。
- 锁屏期间会拦截键盘输入。
- 锁屏底部带有低对比度紧急提示文本。
- 支持后台 daemon 运行方式，并维护 PID 文件。
- 支持通过 `eye_protection_lock.windows_service_host` 接入原生 Windows 服务宿主。
- 支持从 `~/.config/eye-protection-lock/config.toml` 加载 TOML 配置，并允许 CLI 参数覆盖。
- 当前文档与项目约定中给出了日志路径 `~/.local/share/eye-protection-lock/app.log`。
- 已包含 CLI、配置、daemon、锁屏、Windows service host、Windows service helper 的测试。
- 已包含 Windows 测试工作流和构建工作流。

## Quick Start

如该项目尚未发布到 PyPI，可直接使用源码安装或本地依赖安装。

```bash
pip install -r requirements.txt
python -m eye_protection_lock --help
python -m eye_protection_lock lock-now --duration 15 --message "测试消息"
python -m eye_protection_lock start
python -m eye_protection_lock status
```

如使用 Poetry：

```bash
poetry install
poetry run python -m eye_protection_lock --help
```

默认配置文件路径：

```text
~/.config/eye-protection-lock/config.toml
```

配置示例：

```toml
[general]
interval = 1800
duration = 60
message = "请休息一下，放松眼睛。"
log_level = "INFO"
```

## FAQ

### `start` 和 `install` 有什么区别？

`start` 会启动当前用户会话下的后台 daemon；`install` 会注册原生 Windows 服务，并通过 `eye_protection_lock.windows_service_host` 启动守护逻辑，通常需要管理员权限。

### `status` 会检查什么？

它会先检查 daemon 的 PID 文件；若没有用户态 daemon，再回退到 Windows service 状态，并输出 `running`、`stopped` 或 `not_installed`。

### 当前锁屏实现到了什么程度？

当前实现会创建全屏黑底、置顶窗口，显示配置中的消息内容，并每秒刷新倒计时，同时在底部显示低对比度的紧急提示文字。

### 这是跨平台工具吗？

目前不能夸大为完整跨平台产品。仓库中有部分条件依赖与通用 Python 代码，但服务接入和主要使用场景仍以 Windows 为主。

### 配置和日志文件在哪里？

配置文件路径为 `~/.config/eye-protection-lock/config.toml`。当前项目文档同时给出默认日志文件位置为 `~/.local/share/eye-protection-lock/app.log`。

## Related Projects / Ecosystem

- 仓库地址：https://github.com/PerryLink/eye-protection-lock
- Python 命令入口：`eye-protection-lock = eye_protection_lock.cli:main`
- Windows 服务宿主模块：`eye_protection_lock.windows_service_host`
- 示例配置：`./config.example.toml`
- CI 工作流：
  - `./.github/workflows/test.yml`
  - `./.github/workflows/publish.yml`

## License

Apache License 2.0
