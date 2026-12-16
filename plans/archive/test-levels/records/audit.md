# Audit record

base-commit: 3ee7f8cad3cf1bb6f3aadc811be20e53ccb6ac20
python-version: 3.12.3
documented-command: PYTHONPATH=src python -m unittest discover -s tests -v
suite-command: PYTHONPATH=src python -c "import sys,unittest; r=unittest.TextTestRunner(stream=sys.stdout,verbosity=2).run(unittest.defaultTestLoader.discover('tests')); sys.exit(not r.wasSuccessful())"
id-format: unittest-verbose
runs: 3
ci-command: plan-preflight.yml: python3 scripts/plan_preflight.py --all
run-1-seconds: 7.1
run-1-exit: 0
run-1-ids: 94
run-1-id-hash: bf922b1eef52c441
run-2-seconds: 6.9
run-2-exit: 0
run-2-ids: 94
run-2-id-hash: bf922b1eef52c441
run-3-seconds: 6.9
run-3-exit: 0
run-3-ids: 94
run-3-id-hash: bf922b1eef52c441
report-split: no
median-seconds: 6.9
ids-equal: yes
result: pass

## Report stream note

The documented command (`documented-command`) failed the first audit with `report-split: yes`.
The test `test_missing_registry_cli_does_not_block_wrapper` writes a line to stderr.
The line splits one result line, so the tool parsed 93 of 94 tests.
`suite-command` has the same discovery (`tests`, pattern `test*.py`), the same
verbosity and the same exit status. It writes the runner report to stdout. The Declare step must use it.
The audit passed with it: 94 IDs in each of three runs, one hash.

## Gap

gap-tests: 94

Hosted CI has one workflow, `plan-preflight.yml`. It runs `python3 scripts/plan_preflight.py --all` only.
No hosted workflow runs a test ID of the offline suite, so all 94 IDs are in the gap.

- `test_cli`, `test_cli_resume`, `test_core`: registry CLI and core. Reason: no workflow runs them.
- `test_plan_preflight`: tests of the plan check. Hosted CI runs the script, not its tests.
- `test_setup`, `test_setup_hook_context`, `test_setup_hook_launcher`, `test_setup_hook_watch`: setup and hooks. Reason: no workflow runs them.
- Skipped by design in this environment (15 IDs): Windows or WSL mount tests, opt-in network namespace mocks (`test_setup_*_mock`, `test_setup_installed_mock`), real agent test (`test_setup_real_agents`), and `test_setup_windows`. They count as IDs; a skip is not a pass.
