# Baseline: agent-context test and CI coverage

2026-12-12. Tested tree `00261ee30a5961a57372111a4b287185cc2c2a61`, main at query time, in an isolated clean worktree. Linux WSL2 x86_64, kernel 6.6.87.2; Python 3.12.3, PyYAML 6.0.1. `pyproject.toml` requires Python >=3.10, PyYAML >=6,<7, setuptools >=61; no lock file is tracked. Commands run from repository root, local temporary files on Linux, no dependency installation. First run is first observed run, not a controlled cold-cache or cold-install measurement; later runs are warm-ish, with cache state uncontrolled. No external agent, model, deploy or publish was launched.

## Gates and measurements

`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests -v`, with a disposable scratch TMPDIR, produced 94 tests and 15 skips each time: unittest elapsed 8.881, 8.673, 7.895 s; wall 9.01, 8.81, 8.00 s; user 5.97, 5.86, 5.22 s; system 1.51, 1.44, 1.24 s. These include subprocesses and setup; no isolated cold setup measurement was available. `python3 scripts/plan_preflight.py --all` passed three times, wall 0.03 s each, zero errors and notes for both active plans. Baseline step gate additionally requires this record to exist. Full inventory and skip reasons below come from the first verbose run; successful subtests do not appear individually in unittest output, so their exact input sets remain authoritative in the test sources and JSON/Markdown fixtures, which must be compared at verification.

Opt-in variables `AGENT_CONTEXT_CLAUDE_MOCK`, `AGENT_CONTEXT_CODEX_MOCK`, `AGENT_CONTEXT_COPILOT_MOCK`, `AGENT_CONTEXT_INSTALLED_MOCK`, `AGENT_CONTEXT_SETUP_REAL_AGENTS`, and `AGENT_CONTEXT_CROSS_TEST` were unset. The named opt-in mock integrations require isolated networking and real vendor executables, so they were not executed under the no-external-agent constraint. `tests/test_setup_windows_real.ps1`, Windows PowerShell and Windows/WSL shared-mount and real-agent acceptance were not run. These skips are not passes and do not establish Windows or actual vendor behavior. `AGENT_CONTEXT_TEST_PARENT` was unset: no shared Windows profile filesystem test was performed.

## Hosted control and evidence

The only tracked workflow is `plan-preflight`, triggered on push and pull_request with `contents: read`; job/check `preflight` uses ubuntu-latest, checkout pinned to `11d5960a326750d5838078e36cf38b85af677262` (v4.4.0), and `python3 scripts/plan_preflight.py --all`. No dependency setup, tests, artifact or deploy stages exist in this workflow. Authenticated branch and ruleset reads show classic branch protection off, but repository ruleset 27270342 applies deletion, non-fast-forward and pull-request rules: zero generic approvals, code-owner review required, extra approval for unattributed changes, no last-push approval or thread-resolution requirement, merge/squash/rebase allowed. No required status check is listed. No tracked CODEOWNERS file exists, so code-owner coverage must not be assumed. Local full discovery is not a hosted required check.

Hosted `preflight` success for the baseline SHA: [push run 49005753601](https://github.com/dullroar/agent-context/actions/runs/49005753601), job created 17:45:52 UTC, started 17:46:04 (12 s queue), job setup 2 s, checkout 3 s, preflight and post-checkout each <1 s by timestamp resolution, job finished 17:46:10 (6 s duration). Earlier successful push [49005579280](https://github.com/dullroar/agent-context/actions/runs/49005579280) and PR [49005620866](https://github.com/dullroar/agent-context/actions/runs/49005620866) concern prior SHA `2f3b4e47494afe069156f39ec4db0a41a0ade33b`, not this candidate: job queue 2 s each, setup 1 s each, checkout <1 s / 1 s, preflight <1 s each. Timestamps have whole-second resolution; total job and run timestamps include overhead. No hosted dependency or deployment stage to time, and no release/publish operation was performed.

## Measured repetition and contract ownership

`core.records` enumerates once and calls `read_record` once per eligible file; `read_record` validates filename, snapshots bytes, parses YAML and validates metadata, then binds filename to ID. `cli.run` passes those loaded tuples to list/search and uses the matching tuple for show/resume. Thus a successful listing or resume scan does not reread an individual record for its consumer. Different CLI invocations intentionally rescan; this preserves fresh snapshots and failure behavior. `show` serialization validates its already loaded metadata; no hash or persistent cache is involved.

A focused instrumented in-process run of core, CLI and resume (27 tests, 3 skips, 2.273 s) counted 52 calls to `test_core.sample`, 167 `parse_record`, 256 `validate_metadata`, 96 `read_record`, and 94 `_read_snapshot`. These counts include deliberately distinct invalid/round-trip cases and do not include child processes. `sample` reads/parses the same fixture 52 times; 520 calls took 0.157 s in a same-environment microbenchmark, approximately 0.016 s per 52 calls, versus an 8–9 s full gate. This is a projection, not an end-to-end improvement measurement. No syscall profiler was available; subprocess starts, hashing and installer setup counts across the full process tree were not measured. Installer tests create separate temporary homes and run installation operations repeatedly to exercise different detection, hook, rerun, failure and teardown states; the three vendor mock files also build separate isolated environments and are skipped here. These are not demonstrated equivalent setups and must not be combined without preserving isolation. The highest observed repeated identical fixture operation is the 52 sample loads; its measured cost does not support a worthwhile optimization by itself.

Candidate assertion overlaps are *not* removal decisions:

| Invariant and input | Existing owner/layer and observable effect | Why retain distinct paths |
| --- | --- | --- |
| Valid/invalid YAML and schema inputs | `test_core.CoreTests.test_fixtures`, `test_metadata_rules`; fixture parse and validation errors | Different malformed bytes, fields, round trips and per-field rules have distinct contracts. |
| Invalid records and warnings | `test_core.CoreTests.test_bad_files_reported_and_id_consistency`; `test_cli.CliTests.test_invalid_and_write_failure`; `test_cli_resume.ResumeTests.test_ambiguous_missing_and_malformed` | Core scan result, CLI exit/reporting, and no-launch resume are different observable layers. |
| Unavailable record | `test_core.CoreTests.test_scan_reports_an_unavailable_record_without_losing_others`; `test_cli_resume.ResumeTests.test_unavailable_lookup_is_zero_and_does_not_launch`; OS-specific sharing tests | Scan classification, failure-open status, launch prohibition, and actual OS sharing differ. |
| Search/identity | `test_core.CoreTests.test_search_fields_and_unicode`; `test_cli.CliTests.test_end_to_end_and_two_topics` | In-process matching and command/output/stable IDs differ. |
| Session handoff | `test_cli_resume` fake executables for Claude/Codex/Copilot plus Windows mock | Argument vectors, streams, exit, unsafe IDs and platform dispatch differ; no actual agent acceptance follows. |
| Installation | `test_setup.py` detection combinations, hooks, preserved user modifications, failures and teardown; separate opt-in vendor integrations | Each has different state, process boundary or vendor path. No assertion has been shown equivalent at the same layer and environment. |

Recommendation for step 02: retain the existing assertions and production scan; adopt the measured no-change path unless profiling the complete process tree identifies a material duplicate. If fixture caching is pursued despite the small measured cost, return independent deep copies and test mutation isolation and changed input; never cache malformed inputs or cross-command snapshots. A full process-tree count, isolated cold setup and Windows/shared-mount evidence remain open. The step's prescribed production changes and assertion removals are not justified by the observed measurements; its owner should reconcile the plan with the goal's measured no-change option before changing scope.

## Test inventory (unittest IDs and skip reasons)

```text
test_end_to_end_and_two_topics (test_cli.CliTests.test_end_to_end_and_two_topics) ... ok
test_independent_concurrent_processes (test_cli.CliTests.test_independent_concurrent_processes) ... ok
test_invalid_and_write_failure (test_cli.CliTests.test_invalid_and_write_failure) ... ok
test_listing_does_not_wait_for_advisory_writer_lock (test_cli.CliTests.test_listing_does_not_wait_for_advisory_writer_lock) ... ok
test_locked_record_is_reported_without_failing_scripts (test_cli.CliTests.test_locked_record_is_reported_without_failing_scripts) ... skipped 'Windows sharing behavior'
test_wsl_readers_with_exclusive_windows_writer (test_cli.CliTests.test_wsl_readers_with_exclusive_windows_writer) ... skipped 'requires WSL, Windows Python and the shared test mount'
test_ambiguous_missing_and_malformed (test_cli_resume.ResumeTests.test_ambiguous_missing_and_malformed) ... ok
test_handoff_arguments_cwd_streams_exit_and_read_only (test_cli_resume.ResumeTests.test_handoff_arguments_cwd_streams_exit_and_read_only) ... ok
test_missing_and_failed_executable (test_cli_resume.ResumeTests.test_missing_and_failed_executable) ... ok
test_native_program_inherits_pseudoterminal_and_signal_exit (test_cli_resume.ResumeTests.test_native_program_inherits_pseudoterminal_and_signal_exit) ... ok
test_unavailable_lookup_is_zero_and_does_not_launch (test_cli_resume.ResumeTests.test_unavailable_lookup_is_zero_and_does_not_launch) ... ok
test_unsafe_values_and_unknown_vendor_fail_before_executable_lookup (test_cli_resume.ResumeTests.test_unsafe_values_and_unknown_vendor_fail_before_executable_lookup) ... ok
test_windows_dispatch_is_native_not_a_shell (test_cli_resume.ResumeTests.test_windows_dispatch_is_native_not_a_shell) ... ok
test_bad_files_reported_and_id_consistency (test_core.CoreTests.test_bad_files_reported_and_id_consistency) ... ok
test_filename_cases_and_generation (test_core.CoreTests.test_filename_cases_and_generation) ... ok
test_fixtures (test_core.CoreTests.test_fixtures) ... ok
test_metadata_rules (test_core.CoreTests.test_metadata_rules) ... ok
test_new_record_is_complete_before_publication (test_core.CoreTests.test_new_record_is_complete_before_publication) ... ok
test_parallel_independent_creates (test_core.CoreTests.test_parallel_independent_creates) ... ok
test_register_collision_and_two_topics (test_core.CoreTests.test_register_collision_and_two_topics) ... ok
test_rename_changes_discovery_text_not_identity (test_core.CoreTests.test_rename_changes_discovery_text_not_identity) ... ok
test_root_resolution (test_core.CoreTests.test_root_resolution) ... ok
test_scan_reports_an_unavailable_record_without_losing_others (test_core.CoreTests.test_scan_reports_an_unavailable_record_without_losing_others) ... ok
test_search_fields_and_unicode (test_core.CoreTests.test_search_fields_and_unicode) ... ok
test_snapshot_closes_source_before_parsing (test_core.CoreTests.test_snapshot_closes_source_before_parsing) ... ok
test_windows_snapshot_allows_replacement_during_read (test_core.CoreTests.test_windows_snapshot_allows_replacement_during_read) ... skipped 'Windows sharing behavior'
test_write_and_replace_failure_preserve_existing (test_core.CoreTests.test_write_and_replace_failure_preserve_existing) ... ok
test_ancestor_of_only_one_member_cannot_witness_a_conflict (test_plan_preflight.GraphTests.test_ancestor_of_only_one_member_cannot_witness_a_conflict) ... ok
test_block_inline_and_quoted_values_parse_the_same (test_plan_preflight.GraphTests.test_block_inline_and_quoted_values_parse_the_same) ... ok
test_dependency_cycle_gets_a_diagnostic (test_plan_preflight.GraphTests.test_dependency_cycle_gets_a_diagnostic) ... ok
test_done_or_unknown_dependencies_do_not_connect_live_steps (test_plan_preflight.GraphTests.test_done_or_unknown_dependencies_do_not_connect_live_steps) ... ok
test_segment_overlap (test_plan_preflight.GraphTests.test_segment_overlap) ... ok
test_transitively_ordered_pairs_are_ignored (test_plan_preflight.GraphTests.test_transitively_ordered_pairs_are_ignored) ... ok
test_all_checks_only_active_folders_with_steps (test_plan_preflight.PreflightCliTests.test_all_checks_only_active_folders_with_steps) ... ok
test_bad_input_exits_two (test_plan_preflight.PreflightCliTests.test_bad_input_exits_two) ... ok
test_clean_and_done_fixtures_pass (test_plan_preflight.PreflightCliTests.test_clean_and_done_fixtures_pass) ... ok
test_lane_fails_with_gate_of_independent_step (test_plan_preflight.PreflightCliTests.test_lane_fails_with_gate_of_independent_step) ... ok
test_note_is_counted_but_visible_only_on_request (test_plan_preflight.PreflightCliTests.test_note_is_counted_but_visible_only_on_request) ... ok
test_overlap_fails_with_gate_of_one_member (test_plan_preflight.PreflightCliTests.test_overlap_fails_with_gate_of_one_member) ... ok
test_agent_probe_timeout_and_plausible_but_broken_shim (test_setup.SetupTests.test_agent_probe_timeout_and_plausible_but_broken_shim) ... ok
test_codex_override_is_preserved (test_setup.SetupTests.test_codex_override_is_preserved) ... ok
test_copilot_hook_file_is_independent_and_reversible (test_setup.SetupTests.test_copilot_hook_file_is_independent_and_reversible) ... ok
test_detection_combinations_and_wrapper_forwarding (test_setup.SetupTests.test_detection_combinations_and_wrapper_forwarding) ... ok
test_dry_run_does_not_create_root_or_integrations (test_setup.SetupTests.test_dry_run_does_not_create_root_or_integrations) ... ok
test_existing_agent_instructions_are_preserved (test_setup.SetupTests.test_existing_agent_instructions_are_preserved) ... ok
test_existing_instruction_file_is_not_replaced (test_setup.SetupTests.test_existing_instruction_file_is_not_replaced) ... ok
test_failed_copilot_hook_install_preserves_concurrent_user_edit (test_setup.SetupTests.test_failed_copilot_hook_install_preserves_concurrent_user_edit) ... ok
test_failed_instruction_install_preserves_a_new_file_edited_during_setup (test_setup.SetupTests.test_failed_instruction_install_preserves_a_new_file_edited_during_setup) ... ok
test_failed_wrapper_install_preserves_file_edited_during_setup (test_setup.SetupTests.test_failed_wrapper_install_preserves_file_edited_during_setup) ... ok
test_missing_registry_cli_does_not_block_wrapper (test_setup.SetupTests.test_missing_registry_cli_does_not_block_wrapper) ... agent-context: search prior sessions; record useful work with observed IDs.
test_modified_copilot_hook_is_not_removed (test_setup.SetupTests.test_modified_copilot_hook_is_not_removed) ... ok
test_modified_file_is_not_overwritten_or_deleted (test_setup.SetupTests.test_modified_file_is_not_overwritten_or_deleted) ... ok
test_modified_managed_agent_instructions_survive_retry_and_teardown (test_setup.SetupTests.test_modified_managed_agent_instructions_survive_retry_and_teardown) ... ok
test_monitored_wrappers_forward_root_and_preserve_explicit_config (test_setup.SetupTests.test_monitored_wrappers_forward_root_and_preserve_explicit_config) ... ok
test_nonfunctional_shim_and_partial_failure (test_setup.SetupTests.test_nonfunctional_shim_and_partial_failure) ... ok
test_one_question_rerun_inspect_and_uninstall (test_setup.SetupTests.test_one_question_rerun_inspect_and_uninstall) ... ok
test_probe_failure_removes_own_probe (test_setup.SetupTests.test_probe_failure_removes_own_probe) ... ok
test_root_failure_has_no_agent_mutation (test_setup.SetupTests.test_root_failure_has_no_agent_mutation) ... ok
test_supported_hook_installation_for_all_detection_combinations (test_setup.SetupTests.test_supported_hook_installation_for_all_detection_combinations) ... ok
test_start_hook_result_failure_and_timeout (test_setup_claude_mock.ClaudeMockHookTests.test_start_hook_result_failure_and_timeout) ... skipped 'opt-in test requires an isolated network namespace'
test_start_hook_result_failure_and_timeout (test_setup_codex_mock.CodexMockHookTests.test_start_hook_result_failure_and_timeout) ... skipped 'opt-in test requires an isolated network namespace'
test_start_hook_result_failure_and_timeout (test_setup_copilot_mock.CopilotMockHookTests.test_start_hook_result_failure_and_timeout) ... skipped 'opt-in test requires an isolated network namespace'
test_invalid_identifier_uses_manual_fallback (test_setup_hook_context.HookContextTests.test_invalid_identifier_uses_manual_fallback) ... ok
test_invalid_input_and_other_events_do_not_block (test_setup_hook_context.HookContextTests.test_invalid_input_and_other_events_do_not_block) ... ok
test_missing_monitor_reports_that_interruptions_may_be_silent (test_setup_hook_context.HookContextTests.test_missing_monitor_reports_that_interruptions_may_be_silent) ... ok
test_missing_root_marks_a_warning_for_the_launcher (test_setup_hook_context.HookContextTests.test_missing_root_marks_a_warning_for_the_launcher) ... ok
test_missing_root_or_id_produces_warning_without_denial (test_setup_hook_context.HookContextTests.test_missing_root_or_id_produces_warning_without_denial) ... ok
test_missing_root_reports_warning_without_denial (test_setup_hook_context.HookContextTests.test_missing_root_reports_warning_without_denial) ... ok
test_start_event_preserves_opaque_id_and_omits_sensitive_fields (test_setup_hook_context.HookContextTests.test_start_event_preserves_opaque_id_and_omits_sensitive_fields) ... ok
test_timed_out_root_probe_returns_warning (test_setup_hook_context.HookContextTests.test_timed_out_root_probe_returns_warning) ... ok
test_worker_interruption_and_timeout_produce_provider_specific_warnings (test_setup_hook_context.HookContextTests.test_worker_interruption_and_timeout_produce_provider_specific_warnings) ... ok
test_arguments_and_agent_exit_code_are_preserved (test_setup_hook_launcher.HookLauncherTests.test_arguments_and_agent_exit_code_are_preserved) ... ok
test_explicit_agent_config_is_preserved (test_setup_hook_launcher.HookLauncherTests.test_explicit_agent_config_is_preserved) ... ok
test_interrupted_hook_warns_while_agent_work_finishes (test_setup_hook_launcher.HookLauncherTests.test_interrupted_hook_warns_while_agent_work_finishes) ... ok
test_missing_hook_is_reported_while_agent_keeps_running (test_setup_hook_launcher.HookLauncherTests.test_missing_hook_is_reported_while_agent_keeps_running) ... ok
test_monitor_cleanup_failure_does_not_change_agent_exit (test_setup_hook_launcher.HookLauncherTests.test_monitor_cleanup_failure_does_not_change_agent_exit) ... ok
test_monitor_failure_does_not_change_agent_exit (test_setup_hook_launcher.HookLauncherTests.test_monitor_failure_does_not_change_agent_exit) ... ok
test_monitor_setup_failure_does_not_block_agent (test_setup_hook_launcher.HookLauncherTests.test_monitor_setup_failure_does_not_block_agent) ... ok
test_per_launch_config_is_added_without_shell_parsing (test_setup_hook_launcher.HookLauncherTests.test_per_launch_config_is_added_without_shell_parsing) ... ok
test_completion_between_directory_scan_and_liveness_check_is_not_failure (test_setup_hook_watch.HookWatchTests.test_completion_between_directory_scan_and_liveness_check_is_not_failure) ... ok
test_hung_process_produces_bounded_status (test_setup_hook_watch.HookWatchTests.test_hung_process_produces_bounded_status) ... ok
test_interrupted_process_is_reported_without_stopping_host (test_setup_hook_watch.HookWatchTests.test_interrupted_process_is_reported_without_stopping_host) ... ok
test_missing_monitor_directory_is_reported (test_setup_hook_watch.HookWatchTests.test_missing_monitor_directory_is_reported) ... ok
test_normal_completion_has_no_interruption_warning (test_setup_hook_watch.HookWatchTests.test_normal_completion_has_no_interruption_warning) ... ok
test_reported_warning_is_visible_once_even_after_hook_completion (test_setup_hook_watch.HookWatchTests.test_reported_warning_is_visible_once_even_after_hook_completion) ... ok
test_installed_hooks_preserve_user_settings_and_receive_real_session_ids (test_setup_installed_mock.InstalledMockTests.test_installed_hooks_preserve_user_settings_and_receive_real_session_ids) ... skipped 'opt-in test requires an isolated network namespace'
test_real_agents_receive_selected_root_without_a_prompt (test_setup_real_agents.RealAgentWrapperTests.test_real_agents_receive_selected_root_without_a_prompt) ... skipped 'opt-in check requires Linux /proc and real agent CLIs'
test_denied_probe_leaves_agent_configuration_untouched (test_setup_windows.WindowsSetupTests.test_denied_probe_leaves_agent_configuration_untouched) ... skipped 'requires Windows PowerShell and Windows Python'
test_existing_windows_instructions_are_left_unchanged (test_setup_windows.WindowsSetupTests.test_existing_windows_instructions_are_left_unchanged) ... skipped 'requires Windows PowerShell and Windows Python'
test_one_question_and_dry_run (test_setup_windows.WindowsSetupTests.test_one_question_and_dry_run) ... skipped 'requires Windows PowerShell and Windows Python'
test_powershell_install_forwarding_and_safe_teardown (test_setup_windows.WindowsSetupTests.test_powershell_install_forwarding_and_safe_teardown) ... skipped 'requires Windows PowerShell and Windows Python'
test_preflight_precedes_install_and_broken_shim_is_reported (test_setup_windows.WindowsSetupTests.test_preflight_precedes_install_and_broken_shim_is_reported) ... skipped 'requires Windows PowerShell and Windows Python'
test_presence_combinations_no_clobber_and_retry (test_setup_windows.WindowsSetupTests.test_presence_combinations_no_clobber_and_retry) ... skipped 'requires Windows PowerShell and Windows Python'
test_vscode_copilot_shim_is_not_reported_as_installed (test_setup_windows.WindowsSetupTests.test_vscode_copilot_shim_is_not_reported_as_installed) ... skipped 'requires Windows PowerShell and Windows Python'
```

Fixture and parameter inventory: `tests/fixtures/records/{valid,invalid}/*.md`, `tests/fixtures/filenames.json`, `tests/fixtures/plan_preflight/*/steps/*.md`; inline loops and subtests in `tests/test_*.py` define their exact parameter values. The unittest runner reports only failed subtests individually. PowerShell manual cases are in `tests/test_setup_windows_real.ps1`.
