---
gist: "Read me when: you need the proof that the full level of this repository is declared, checked and fresh, and the size of the hosted-CI gap."
---

# Declare record

runner-commit: b25f7b08fe6a66d9b00837db4e65d3170d0d73f2
checked-commit: 142235e7b3bdc5deecae4ddc700553f8d3d2e611
validator: ok
full-level: passed
ids-equal-to-audit: yes
verdict: fresh
gap-tests: 94

## Commands

All paths are relative to `<runner>` (the runner) and `<scratch>` (a folder outside the worktree).

1. `python3 -I <runner>/lib/levels.py validate test-levels.toml`: `levels: ok`.
2. `python3 tests/test_levels_parity.py`: `parity: ok`.
3. `python3 -I <runner>/lib/checkpoint.py check . test-levels <scratch>/rt2/test-levels <checked-commit> --level full`: `CHECK PASSED`. Command 1 took 6.9 s, command 2 took 0.0 s.
4. `python3 -I <runner>/lib/suite_ids.py compare <audit IDs> <check IDs>`: `equal: 94 IDs before, 94 IDs after`, exit 0.
5. `python3 -I <runner>/lib/evidence.py status . test-levels <scratch>/rt2/test-levels`: `verdict fresh`.

## Notes

- The first check (`<scratch>/rt`, commit `f13bfc132d83`) passed, but the ID list was `null`. The check merges stdout and stderr into one log, and one test writes to stderr inside a result line (see the report stream note in `audit.md`). The suite command now ends with `2>/dev/null`. The runner report goes to stdout, so no result is lost. The second check collected 94 IDs.
- The audit did not keep its ID list. The audit IDs were rebuilt with the same suite command (stdout only) on the same tests. `git diff` of `tests`, `src`, `scripts` and `lib` since the audit base commit shows only the new parity script. Its hash prefix `bf922b1eef52c441` equals the audit hash.
- `tests/test_levels_parity.py` is a plain script, not a unittest class. A unittest class would add IDs to the discovery of `tests/` and the IDs would no longer equal the audit.
- Result of the suite: 94 IDs, 79 pass, 15 skipped by design (see `## Gap` in `audit.md`). A skip is not a pass.
- `timeout_minutes = 10`: three times the median of 6.9 s is under the minimum of 10.
- The known difference between the full level and the hosted workflow `plan-preflight.yml`: the full level also runs the offline unittest suite. The workflow runs only `python3 scripts/plan_preflight.py --all`. `ci_only` is empty.
- No CI job was added. The owner decides whether to add one for the 94 IDs in the gap.
- Skipped checks: `scripts/build_indexes.py` and `scripts/check_context.py` do not exist, so they did not run. Remaining risk: none known. A real-agent test and Windows tests were skipped by the suite itself and are not proven here.
