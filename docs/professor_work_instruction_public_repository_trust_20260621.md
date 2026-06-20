# Work Instruction: repo-ready

## Goal

Implement the accepted public-repository trust baseline described in `docs/public_repository_trust_implementation_plan.md`: contribution and security policies, minimal Issue templates, and lightweight test CI, while preserving the read-only scanner contract and zero runtime dependencies.

## Target Project

- Path: `C:\Users\expex\Projects\repo-ready`
- State: `active`
- Last touched at preflight: `2026-06-19T19:50:10.917069+00:00`

## Required Reading

- `C:\Users\expex\Projects\repo-ready\AGENTS.md`
- `C:\Users\expex\Projects\repo-ready\README.md`
- `C:\Users\expex\Projects\repo-ready\pyproject.toml`
- `C:\Users\expex\Projects\repo-ready\docs\public_repository_trust_implementation_plan.md`

## Context

- Markers: `.git`, `AGENTS.md`, `README.md`, `pyproject.toml`, `tests`, `src`
- Existing MIT `LICENSE`: yes; do not replace it
- Existing tests: 8
- Git dirty before these planning documents: false
- Prior SwitchBoard runs for this project: 0
- Relevant Professor project memories: none
- Current Rope decision buffer: 5/5; execution requires an owner-approved lane replacement or Rope revision

## Constraints

- Read project instructions before editing.
- Produce and register a concrete `plan.md` before implementation.
- Keep changes small, explicit, and reversible.
- Do not change scanner code or behavior unless a contradiction makes the plan impossible; report that contradiction instead.
- Keep `dependencies = []` and do not add runtime packages.
- Never expose secret values in policy examples, templates, logs, or reports.
- Do not run paid, live, destructive, publication, or background operations.
- Do not push commits, publish a Release, or change GitHub repository settings.
- Use only the file scope accepted by the planner; flag scope expansion for owner review.
- Summarize files changed, tests actually run, numerical test results, and unresolved concerns.

## Requested Output

Use the SwitchBoard `light` pipeline after owner approval:

1. `planner`: refine the plan and acceptance criteria without editing the target files.
2. `implementer`: make the accepted documentation/template/workflow changes and record exact validation evidence.
3. `verifier`: independently inspect the diff, rerun validation, and emit `Verdict: PASS` or `Verdict: FAIL`.

The final report must include the run ID, status, verdict, artifacts, files changed, commands and numerical results, remaining risks, and the owner decision still required before any push or live GitHub setting change.

## Start Gate

Do not start the run until the owner has approved both:

- which active Rope lane this work replaces (or an explicit Rope revision); and
- the proposed `light` mode.

