# repo-ready

[![CI](https://github.com/officialwhitebird/repo-ready/actions/workflows/test.yml/badge.svg)](https://github.com/officialwhitebird/repo-ready/actions/workflows/test.yml)

`repo-ready` is a read-only preflight checker for projects that are about to be published or backed up on GitHub.

It catches the boring, expensive mistakes before `git push`: likely secrets, oversized files, missing repository basics, weak `.gitignore` coverage, uncommitted changes, and missing tests.

## What it checks

- Git repository, branch, remote, and working-tree state
- `README` and `.gitignore` presence
- common secret filenames such as `.env`, private keys, and credential files
- common credential patterns without printing the matched value
- files above a configurable size threshold
- common `.gitignore` protections
- presence of a Python test suite

The scanner never writes to the inspected project.

## Quick start

```powershell
git clone git@github.com:officialwhitebird/repo-ready.git
cd repo-ready
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .

repo-ready check C:\path\to\project
```

Without installation:

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m repo_ready check C:\path\to\project
```

## Output modes

Human-readable output:

```text
ERROR   secret.filename  .env  Sensitive filename should not be published
WARNING git.dirty        .     Working tree has uncommitted changes

Summary: 1 error, 1 warning, 3 info
```

JSON output for automation:

```powershell
repo-ready check . --json
```

Treat warnings as failures:

```powershell
repo-ready check . --strict
```

Change the large-file threshold:

```powershell
repo-ready check . --large-mb 25
```

## Exit codes

| Code | Meaning |
|---:|---|
| `0` | No blocking findings |
| `1` | Errors found, or warnings found with `--strict` |
| `2` | Invalid command or inaccessible path |

## Scope and limitations

Pattern matching is a safety net, not a proof that a repository contains no secrets. Before making a repository public, also review the staged diff and consider a dedicated history scanner such as Gitleaks. `repo-ready` scans the current filesystem state; it does not inspect prior Git commits in version `0.1.0`.

## Development

```powershell
python -m pytest
python -m repo_ready check . --strict
```

## Contributing and Security

Please refer to the following documents for contributing guidelines and security reporting policies:
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)

## License

MIT

