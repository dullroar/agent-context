---
id: f02-declare
status: done
depends_on: [f01-audit]
touches:
  - test-levels.toml
  - tests/test_levels_parity.py
  - plans/test-levels/records/declare.md
  - plans/test-levels/steps/f02-declare.md
lane: none
requirements: [R2]
gate: test -s test-levels.toml && python3 tests/test_levels_parity.py && grep -q '^validator: ok$' plans/test-levels/records/declare.md && grep -q '^full-level: passed$' plans/test-levels/records/declare.md && grep -q '^ids-equal-to-audit: yes$' plans/test-levels/records/declare.md && grep -q '^verdict: fresh$' plans/test-levels/records/declare.md && grep -Eq '^gap-tests: [0-9]+$' plans/test-levels/records/declare.md && grep -Eq '^runner-commit: [0-9a-f]{40}$' plans/test-levels/records/declare.md && (test ! -f scripts/build_indexes.py || python3 scripts/build_indexes.py --check) && python3 scripts/plan_preflight.py plans/test-levels && (test ! -f scripts/check_context.py || python3 scripts/check_context.py) && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "Gate command of this file passed on 2026-12-15 (parity ok, plan_preflight 0 errors, git diff --check clean; record lines proven in records/declare.md)."
---

# Declare the full level and check the head

## Change

- This repository may lack `scripts/build_indexes.py`, `scripts/check_context.py` or `plans/AGENTS.md`. Run a script only if it exists; the gate does the same. Create no `plans/AGENTS.md`. A `python3 -I` call with a literal path outside this worktree is allowed. To list or read files there, use the Glob and Read tools, not `ls` or `cat`.
- Find the runner as in `f01-audit`. Check `lib/levels.py`, `lib/checkpoint.py`, `lib/evidence.py` and `lib/suite_ids.py`.
- `test-levels.toml` (new, at the root): `schema_version = 1` and `[levels.full]` with the documented test command and the checks of the audit. `ids` from the audit. `timeout_minutes`: three times the median, at least 10. If a workflow runs some tests, set `ci_workflow` and put each CI-only command in `ci_only`. No other level.
- `tests/test_levels_parity.py` (new). Standard library only. Do not import runner code. It checks the keys that it uses. If `ci_workflow` is set, it compares the workflow commands with the full level after the known differences (name each one), and a changed copy in memory must be found.
- Write `plans/test-levels/records/declare.md` with a `gist` key in the front matter, then these lines. Write a line only after you proved it.
  - `runner-commit: <40-character commit of the runner>`
  - `validator: ok` after `python3 -I <runner>/lib/levels.py validate test-levels.toml` prints `levels: ok`.
  - `full-level: passed` after `python3 -I <runner>/lib/checkpoint.py check . test-levels <scratch>/rt/test-levels <head> --level full` ends with `CHECK PASSED`. Commit first.
  - `ids-equal-to-audit: yes` after `python3 -I <runner>/lib/suite_ids.py compare <audit IDs> <check IDs>` exits 0.
  - `verdict: fresh` after `python3 -I <runner>/lib/evidence.py status . test-levels <scratch>/rt/test-levels` prints `verdict fresh`.
  - `gap-tests: <the number of the audit>`
- Add the commands, their times and each skipped check. State that no CI job was added and that the owner decides.

## Do not change

- `.github/workflows/`, `controls.toml`, the pin, the gate and any existing plan. Any test. Any file outside `touches`.

## Done when

- The gate passes. Record the revision, the commands, the results and each skipped check in "Resume notes".

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

- Revision checked: `142235e7b3bdc5deecae4ddc700553f8d3d2e611` (declaration and parity test). Runner commit `b25f7b08fe6a66d9b00837db4e65d3170d0d73f2`.
- Commands and results: see `plans/test-levels/records/declare.md`. Validator `levels: ok`; parity `parity: ok`; full check `CHECK PASSED` (6.9 s); IDs equal (94 and 94); verdict `fresh`; `gap-tests: 94`.
- First check had `ids: null` (stderr merged into the log splits one result line). Fixed with `2>/dev/null` on the suite command. Parity test is a plain script so that no test ID is added.
- Skipped: `build_indexes.py` and `check_context.py` do not exist. The audit ID list was rebuilt (not saved by f01); its hash equals the audit hash. No CI job added; the owner decides.
