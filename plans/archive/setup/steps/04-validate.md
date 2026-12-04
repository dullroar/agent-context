---
id: 04-validate
status: done
depends_on: [setup/03-guides, archive/cli/04-integration]
touches:
  - plans/setup/results.md
lane: integration
gate: "manual: execute the step checks and record exact commands and results"
requirements: [R1, R2, R3, R4, R5, R6, R7]
evidence: "2026-11-08: after integration, full offline suite discovered 75 tests: local WSL passed 60/skipped 15, shared-root WSL passed 61/skipped 14 including the cross-host reader check, and Windows Python passed 33/skipped 42. The installed three-agent WSL integration passed with local synthetic providers under the shared root, including existing hooks, observed IDs, interrupted and stalled hooks, missing-root warnings, rerun and teardown. Both installer entry points were exercised in their target shells with disposable settings. Exact commands, skips, manual cases and limitations are in ../results.md; authenticated and non-CLI acceptance remains in the WSL plan."
---

# Validate setup with the CLI and record handoff

## Change

Run setup tests and the complete CLI offline suite after integration. Check no-clobber, repeatability, reversal, missing CLI, write failures, quoting and warning/timeout behavior. Record exact evidence and untested interfaces, and link the WSL test plan.

Run both installer entry points in their target shell/OS when available, using
disposable agent configurations. Verify the one-question flow, root preflight
before any agent changes, independent detection and correct installation for
all three agents, missing/unsupported/shim reporting, and safe retries after
partial failure. Record an unavailable platform check as blocked, not passed.

Include preflight and integration cases under the chosen Windows-profile
`ai-dist-mem` mount and the Windows spelling of the same base. Record access,
failure-open and cleanup results separately from local temporary controls.

## Dependencies and boundaries

Complete the cross-plan and local prerequisites in `depends_on` first. Follow
[setup spec](../spec.md) and [execution protocol](../../../README.md). Only touch
the files listed above; serialize any overlapping work. Do not weaken protected
checks or change unrelated files. Coordinate spec and shared documentation edits
with their owner.

## Completion and record

The change and the relevant requirement checks are complete, or a specific
blocking decision is escalated. Record source links or exact command/manual
procedure, environment, date, result and limitations in `evidence`; set
`status: done` only when the checks actually pass. Do not mark unavailable or
skipped verification as passed.
