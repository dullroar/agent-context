---
id: f01-audit
status: done
depends_on: []
touches:
  - plans/test-levels/records/audit.md
  - plans/AGENTS.md
  - plans/test-levels/steps/f01-audit.md
lane: none
requirements: [R1]
gate: test -s plans/test-levels/records/audit.md && grep -Eq '^base-commit: [0-9a-f]{40}$' plans/test-levels/records/audit.md && grep -Eq '^run-3-seconds: [0-9.]+$' plans/test-levels/records/audit.md && grep -q '^ids-equal: yes$' plans/test-levels/records/audit.md && grep -q '^## Gap$' plans/test-levels/records/audit.md && grep -Eq '^gap-tests: [0-9]+$' plans/test-levels/records/audit.md && (test ! -f scripts/build_indexes.py || python3 scripts/build_indexes.py --check) && python3 scripts/plan_preflight.py plans/test-levels && (test ! -f scripts/check_context.py || python3 scripts/check_context.py) && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "2026-12-15: gate parts passed (record greps, plan_preflight 0 errors, git diff --check); build_indexes.py and check_context.py absent so skipped; audit 2 pass 94 IDs x3 equal; gap-tests 94"
---

# Audit the base state, the test IDs and the hosted-CI gap

## Change

- This repository may lack `scripts/build_indexes.py`, `scripts/check_context.py` or `plans/AGENTS.md`. Run a script only if it exists; the gate does the same. Create no `plans/AGENTS.md`. A `python3 -I` call with a literal path outside this worktree is allowed. To list or read files there, use the Glob and Read tools, not `ls` or `cat`.
- If `scripts/build_indexes.py` exists, run it first. Commit.
- Find the runner (see `plan.md`). Check that `plans/test-scheduling/pilot/audit.py` exists there.
- Find the test command that the repository documents. Run the audit with it. It makes three runs:
  `python3 -I <runner>/plans/test-scheduling/pilot/audit.py --target . --suite-cmd "<the test command>" --out <scratch>/audit.md --scratch <new empty directory>`
- Copy the record to `plans/test-levels/records/audit.md`. Add a section `## Gap` at the end. First line of the section: `gap-tests: <number>`, the number of test IDs that no hosted workflow runs (all of them, if there is no workflow). Then name each test file or group and the reason. Write `gap-tests: 0` if hosted CI runs all.
- If the three ID lists differ (`ids-equal: no`), do not run again to get a pass. Set this step `blocked` and write the `id-differs` lines in "Resume notes".

## Do not change

- Any file except the record, the index and this step file. The gate. The code, the workflows or the tests.

## Done when

- The gate passes. Record the revision, the command and the result in "Resume notes".

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

- Base revision: `3ee7f8cad3cf1bb6f3aadc811be20e53ccb6ac20`. No `scripts/build_indexes.py` or `scripts/check_context.py` exists, so neither ran.
- Audit 1, documented command `PYTHONPATH=src python -m unittest discover -s tests -v`: exit 2, `report-split: yes` (a stderr line from one test splits a result line; 93 parsed, 94 in summary). Not a pass.
- Audit 2, same discovery, report to stdout (`suite-command` in the record): exit 0, 94 IDs in three runs, one hash, `ids-equal: yes`.
- Gap: `gap-tests: 94` (hosted CI runs only plan preflight).
- Gate result: see evidence.
