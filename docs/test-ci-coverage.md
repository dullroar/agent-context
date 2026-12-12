# Test and CI maintenance

Run the offline suite from the repository root with PyYAML installed:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Run `python3 scripts/plan_preflight.py --all` for the plan graph. The hosted `preflight` job runs that plan check; it does not run the full offline suite. Check the workflow and branch rules at review time rather than assuming the job is required or that a previous run covers the candidate.

Before adding a test, find the existing assertion owner and compare its input, observable behavior, layer and environment. Preserve distinct negative cases, failure-open behavior, paths, races and platform or vendor boundaries. When retiring an assertion, map it to a retained owner and update links from every requirement and gate it covers. Run the affected checks and full applicable suite.

Reuse a validated metadata snapshot within a run or isolated worker when measurements justify it. Keep mutable test state, temporary files and environments independent. For a longer-lived cache, verify refresh after changes and replacement, missing and malformed inputs, and mutation isolation. Parser validation tests still need distinct inputs. The current scan already passes loaded records to its consumers; the measured fixture-repeat decision is in the [baseline](../plans/archive/test-ci-coverage/records/baseline.md) and [reuse record](../plans/archive/test-ci-coverage/records/reuse.md).

Record the exact candidate revision and any staged, unstaged or untracked changes, command, environment, outcomes and skip reasons. A skipped check is not a pass. Preserve Windows and WSL shared-mount checks and opt-in vendor integration and real-agent acceptance as separate evidence; Linux offline tests do not establish those results. Use the selected test base and access rules in [plans/README.md](../plans/README.md#shared-windowswsl-test-location), and obtain separate authorization where live agents or external systems are involved.

For a review, give a fresh read-only reviewer the fixed base and head or exact local snapshot, the rules, plan, patch and evidence, without publication credentials. Use the repository review skill. Record findings, decisions, repairs, checks and unresolved limits; rerun affected checks after repairs. Do not treat results for an earlier revision as evidence for the final candidate. For intentional shortcuts, use the template marker convention only for a real limit with an observable revisit condition; any shortcut scanner remains opt-in.
