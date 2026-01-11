# Contributing to eye-protection-lock

Thanks for your interest in contributing to `eye-protection-lock`.

Community contributions are welcome, including bug reports, testing feedback, documentation improvements, and pull requests. That said, this project is currently maintained primarily by one person, so review cycles and feature decisions may take time. Please keep reports and proposals focused, reproducible, and aligned with the current scope of the project.

## Project Maintenance Status

`eye-protection-lock` is an actively maintained personal project focused on a Windows-first Python CLI for forced eye-rest enforcement. The repository currently includes a command-line interface, configuration loading, daemon behavior, lock screen logic, and Windows service integration.

Because maintenance is primarily handled by a single maintainer:

- bug fixes and small improvements are easier to review than large redesigns
- feature requests may be accepted, deferred, or declined based on project scope
- pull requests that are small, tested, and clearly explained are much more likely to be merged

## How to Report Bugs

If you find a bug, please open a GitHub Issue and include enough detail for someone else to reproduce it.

Please use this issue report structure:

- Summary: one clear sentence describing the problem
- Environment: Python version, OS version, and whether you used `requirements.txt` or Poetry
- Installation method: `pip install -r requirements.txt` or `poetry install`
- Command or workflow: the exact command you ran, such as `python -m eye_protection_lock start`
- Steps to reproduce: numbered steps
- Expected behavior: what you thought would happen
- Actual behavior: what actually happened
- Logs or traceback: relevant output from the terminal or log file
- Screenshots: optional, especially if the issue involves the fullscreen lock screen

Before opening a new issue, please check whether the same problem has already been reported.

## Local Development Setup

This repository uses Python, pytest, and Poetry metadata, while the current CI test workflow in `./.github/workflows/test.yml` installs dependencies from `requirements.txt` and runs `python -m pytest -v` on Windows.

### Option 1: Setup with requirements.txt

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pytest -v
```

### Option 2: Setup with Poetry

```bash
poetry install
poetry run python -m pytest -v
```

Useful commands during development:

```bash
python -m eye_protection_lock --help
python -m pytest tests/test_cli.py -v
python -m pytest tests/test_config.py -v
```

The main project configuration is defined in `./pyproject.toml`, and the automated test workflow is defined in `./.github/workflows/test.yml`.

## Code Style and Tests

Please keep contributions consistent with the current Python codebase.

- Follow PEP 8 for naming, layout, imports, and general readability
- Keep functions and modules focused on one responsibility
- Prefer clear, explicit code over clever shortcuts
- Add or update tests when behavior changes
- Run pytest locally before opening a pull request

The repository already uses these Python development tools and conventions:

- `pytest` for tests
- Poetry metadata in `pyproject.toml`
- `black` configuration in `pyproject.toml`
- optional `mypy` configuration in `pyproject.toml`

At minimum, please make sure this passes locally:

```bash
python -m pytest -v
```

## Pull Request Workflow

1. Fork the repository and create a focused branch for your change.
2. Make the smallest change that solves one problem well.
3. Add or update tests when needed.
4. Run the relevant test suite locally, and preferably run the full `python -m pytest -v` command before submitting.
5. Open a pull request with a clear title and description.

Please include the following in your pull request description:

- what changed
- why the change is needed
- how you tested it
- any Windows-specific behavior, service behavior, or lock-screen behavior that reviewers should know about

For smoother review:

- keep PRs small and focused
- avoid unrelated refactors
- avoid mixing formatting-only changes with behavior changes unless necessary
- be responsive to review comments and follow-up questions

## Final Note

Thanks again for helping improve `eye-protection-lock`. Well-scoped issues and tested pull requests are especially valuable for a project with a single primary maintainer.

If you find this project helpful, please give it a ⭐️ Star!
