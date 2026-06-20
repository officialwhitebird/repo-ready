# Public Repository Trust Baseline — Implementation Plan

## Objective

Strengthen `repo-ready` as a trustworthy public repository without changing its scanner behavior or its zero-runtime-dependency design.

## Current State

- Repository: `officialwhitebird/repo-ready`
- Local path: `C:\Users\expex\Projects\repo-ready`
- Branch: `main`
- Working tree at planning time: clean and synchronized with `origin/main`
- Release: `v0.1.0`
- Existing basics: `README.md`, `LICENSE` (MIT), `.gitignore`, `pyproject.toml`, and 8 tests
- Missing public-project guidance: contribution policy and security reporting policy
- Missing automated verification: no GitHub Actions workflow is present

## Scope

### Deliverables

1. Add `CONTRIBUTING.md` with a small, reproducible local development and pull-request flow.
2. Add `SECURITY.md` with supported-version and private vulnerability-reporting guidance that does not invite secrets into public Issues.
3. Add concise GitHub Issue templates for bug reports and feature requests.
4. Add one lightweight GitHub Actions workflow that runs the test suite on supported Python versions for `push` and `pull_request`.
5. Update `README.md` only where links to the new policies or CI status materially improve navigation.
6. Verify local tests, repository preflight behavior, workflow syntax, deterministic file scope, and absence of exposed secret values.

### Explicitly Out of Scope

- Scanner feature changes, new checks, or exit-code changes
- Runtime dependencies
- Automated publishing to PyPI
- Dependabot, release automation, background processes, or paid services
- Branch protection or other live GitHub settings
- Rewriting Git history, deleting files, or changing the existing MIT license
- Changes to `portfolio`, profile README, or other repositories

## Constraints

- Read and preserve `AGENTS.md` and the read-only scanner contract.
- Keep runtime code on the Python standard library.
- Do not print or copy secret values.
- Prefer a single clear CI workflow over overlapping automation.
- Use current supported major versions of official GitHub Actions, verified from primary documentation at implementation time.
- Do not push, publish, create a Release, or alter live GitHub settings without a separate explicit owner decision.
- The current Professor Rope has a full 5/5 decision buffer. Implementation may start only after the owner identifies which active lane this work replaces or explicitly revises the Rope.

## SwitchBoard Execution Plan

Recommended mode: `light`.

Reason: the scope is small and reversible, scanner behavior is unchanged, and the required separation is adequately covered by `planner -> implementer -> verifier`.

### Planner

- Reconcile this plan against current repository contents.
- Confirm the minimum file set and exact acceptance criteria.
- Check that CI does not contradict Python support declared in `pyproject.toml`.
- Produce `plan.md`; do not edit the target repository.

### Implementer

- Implement only the accepted file set.
- Preserve existing user work and avoid unrelated formatting.
- Record files changed and commands actually run in `implementation.md`.
- Do not push or alter GitHub settings.

### Verifier

- Inspect the diff for scope, safety, policy clarity, and workflow correctness.
- Run the validation commands below.
- Confirm the scanner remains read-only and runtime dependencies remain empty.
- Return an explicit `Verdict: PASS` or `Verdict: FAIL` in `verification.md`.

## Acceptance Criteria

- `CONTRIBUTING.md` gives working setup, test, preflight, and PR instructions.
- `SECURITY.md` directs vulnerability reports to a private GitHub channel or a clearly marked owner-approved private channel; public Issues are discouraged for sensitive reports.
- Issue templates collect reproducible information without requesting credentials or secret values.
- CI runs on `push` and `pull_request`, installs only development/build necessities, and executes `python -m pytest -q`.
- `pyproject.toml` still declares `dependencies = []`.
- All existing tests pass; test count is at least 8.
- `python -m repo_ready check .` completes with no error findings. A warning caused only by the intentionally dirty implementation worktree is documented, not concealed.
- `git diff --check` passes.
- No unrelated repository or live GitHub setting is changed.

## Validation Commands

```powershell
python -m pytest -q
$env:PYTHONPATH = "$PWD\src"
python -m repo_ready check .
git diff --check
git status --short
```

The verifier should additionally inspect the workflow and templates as data files and report any validation tool that was unavailable rather than claiming it ran.

## Rollback

Before commit or push, rollback consists only of removing the newly added policy/template/workflow files and reverting the narrow README link changes. No history rewrite is required.

## Owner Decision Gate

The plan is ready, but implementation is parked because the active decision buffer is full. Before SwitchBoard starts, the owner must:

1. identify the active lane this replaces, or explicitly authorize a Rope revision; and
2. approve the proposed SwitchBoard mode (`light`).

