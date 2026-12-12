# Verification

2026-12-12. Baseline `00261ee30a5961a57372111a4b287185cc2c2a61`; paired candidate `b2aafb12f9a7252386c766324ab63e5301ba4cfe`; review-closure head `0cc330ccec7a5cf79b1494b23edb509adfeac4d3`. The working tree also contains this verification record. `git diff --quiet 00261ee HEAD -- src tests .github pyproject.toml` returned zero: product, tests, workflow and dependency declarations match baseline. `git diff --name-status b2aafb1 HEAD` lists only `plans/test-ci-coverage/records/review.md` and `plans/test-ci-coverage/steps/03-guidance.md`; the paired candidate precedes that administrative review closure and this record. Results below are not a hosted check of the eventual PR head.

## Coverage and contracts

No product or test assertion was changed or removed. All 94 baseline unittest IDs retain their owners; [assertion ownership](assertions.md) maps the suspected overlap groups and links the full method and skip inventory. Successful subtest input sets remain unchanged because the test and fixture trees match. No line coverage was measured. The retained malformed front-matter owner detected the fixed scratch mutation described in [reuse](reuse.md); it failed the intended `missing_delimiter.md` subtest. This is representative, not an exhaustive mutation analysis.

Full offline discovery passed in all six paired runs with 94 tests and 15 skips. Exact verbose IDs, outcomes and skip reasons matched across all six runs. The skipped Windows, WSL shared-mount and opt-in vendor/real-agent checks remain unverified in this environment; no external agents or model calls were made. See [baseline](baseline.md) for exact skipped IDs and manual PowerShell route. No real-agent or Windows timing is inferred from Linux.

The workflow tree is byte-identical to baseline: `plan-preflight` runs on push and pull_request, with `contents: read`, checkout pin and a single `preflight` job. It has no tag, dispatch, schedule, release, matrix, artifact or deploy wiring to change. Baseline hosted job success is documented in [baseline](baseline.md#hosted-control-and-evidence). The authenticated branch rules at baseline listed no required CI status, while enforcing other rules; recheck them at PR time. The exact eventual PR head, latest job attempt and checkout SHA have not been verified. They remain pending the authorized publication workflow; do not treat the baseline or another head's success as current-candidate evidence.

## Paired local timings

Three alternating baseline/candidate pairs ran from separate read-only snapshots on the same WSL2 Linux host, Python 3.12.3 and PyYAML 6.0.1, using disposable Linux scratch, unset vendor/cross-platform opt-ins and `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests -v`. Times include subprocesses and setup; caches were not controlled. Pair order was baseline then candidate each time.

| Pair | Baseline wall seconds | Candidate wall seconds | Baseline / candidate unittest seconds |
| --- | ---: | ---: | --- |
| 1 | 7.65 | 7.68 | 7.551 / 7.579 |
| 2 | 7.74 | 7.36 | 7.634 / 7.264 |
| 3 | 7.38 | 7.49 | 7.286 / 7.392 |
| Median | 7.65 | 7.49 | 7.551 / 7.392 |
| Range | 7.38–7.74 | 7.36–7.68 | 7.286–7.634 / 7.264–7.579 |

The 0.16 s median difference is not evidence of a speedup: code and tests are identical, only three pairs were run, and ordinary timing variation and execution order are uncontrolled. No cold setup or hosted-runner extrapolation is claimed. Baseline preflight ran three times at 0.03 s each; the step gate reruns it for the current working tree. The independent read-only review and its scope and limits are in [review](review.md).

## Remaining gate

This step's local gate checks this record, all-plan preflight and `git diff --check`. Exact final-head hosted evidence and any applicable external-platform acceptance remain outstanding; the plan is not complete or ready to archive on this record alone.

## Hosted implementation candidate

The existing `preflight` job passed on attempt 1 for [PR #7](https://github.com/dullroar/agent-context/pull/7). GitHub reported base `00261ee30a5961a57372111a4b287185cc2c2a61` and implementation head `f2c20e1d78690e635515883b7fa574f20a1be512`. The synthetic merge candidate `88bab41371501925414eb3a74b9fc5699c94c142` had those parents and the same tree as the head. [Actions result](https://github.com/dullroar/agent-context/actions/runs/49013858554)

The archive update requires its own exact-head hosted result before merge. The PR keeps this final run and merge record.
