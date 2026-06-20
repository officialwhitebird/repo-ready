# Contributing to repo-ready

Thank you for considering contributing to repo-ready. Please follow the instructions below to set up your environment and submit contributions.

## Local Development Setup

To set up a local development environment, clone this repository and install the development dependencies in a virtual environment:

1. Create a virtual environment:
   python -m venv .venv

2. Activate the virtual environment:
   - On Windows (PowerShell):
     .\.venv\Scripts\Activate.ps1
   - On macOS/Linux:
     source .venv/bin/activate

3. Install the package in editable mode:
   python -m pip install -e .

Note: repo-ready has no runtime dependencies.

## Running Tests

We use pytest to run the test suite. Before submitting your changes, ensure that all tests pass:

python -m pytest

To run the tests quickly:

python -m pytest -q

## Running the Preflight Checker

To verify your changes do not violate the repository health rules, run the preflight checker on the repo-ready directory itself:

On Windows (PowerShell):
$env:PYTHONPATH="src"
python -m repo_ready check .

On macOS/Linux:
PYTHONPATH=src python -m repo_ready check .

Ensure that no error findings are reported. If there are dirty-worktree warnings, make sure they are documented or expected.

## Pull Request Guidelines

When submitting a pull request:

- Keep changes small, explicit, and focused.
- Ensure that the scanner remains read-only: it must never modify files in the inspected repository.
- Do not add any external runtime dependencies (dependencies in pyproject.toml must remain empty).
- Do not format unrelated files.
- Add test coverage for any new features, checks, or exit-code behavior.
- Never include sensitive credentials, tokens, or personal information in your commits, pull requests, issues, or logs.
