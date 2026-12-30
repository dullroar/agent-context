# agent-context

**Personal research:** This repository is Jim Lehmer's personal research.
It explores ideas and possible designs; I may or may not implement them.

A local-first, filesystem-native registry for finding the *conversation or
agent session that did the work*, across coding-agent vendors and machines.

The reference CLI creates and searches portable session pointers. It needs
no daemon, database, MCP server or access to the original transcript.

## Problem

Vendor-native chat titles and session IDs are poor human discovery keys. A
project can have many sessions with the same generic prompt but materially
different outcomes. The human needs a durable answer to: "where was that
conversation about that thing?"

## v0 scope

- One independent, filesystem-visible record per session/topic.
- Stable identity plus short, human-recognizable subject slug.
- A pointer to the vendor-native session or transcript, not a copied transcript.
- Git-friendly, Markdown-first records and deterministic local search.
- Failure-open adapters: registry recording must never block normal agent work.

Out of scope for v0: transcript migration, semantic memory retrieval, a cloud
service, distributed locking, or a new runtime protocol.

## Start here

- [Design](DESIGN.md) — architecture and explicit non-goals.
- [Interoperability research](RESEARCH.md) — adjacent standards and gaps.
- [Initial protocol spec](specs/0001-filesystem-session-registry.md).
- [Coordinated plans](plans/README.md) — research, CLI, setup, and WSL testing.
- [Agent setup and manual workflow](docs/setup.md).
- [Repository memory](MEMORY.md) — accumulated operational findings.

## Agent setup

After installing the CLI, run `./scripts/setup.sh` in Bash on Linux/WSL or
`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1`
in Windows PowerShell. Each asks for the registry location unless it is supplied
as an argument. Setup reports each agent's result and any manual step. See the
[setup guide](docs/setup.md) for launchers, inspection, updates, teardown,
shared-root verification and the tested interface matrix.

## CLI

Use Python 3.10 or newer. Pip installs the required version of PyYAML
(`>=6.0.5,<7`) from [the package metadata](pyproject.toml). From this
checkout, install the CLI with:

```bash
python -m pip install .
```

After installation the CLI works offline. `AGENT_CONTEXT_HOME`, when set,
selects the registry root. Otherwise it uses `~/.local/share/agent-context` on
Linux/WSL and `%LOCALAPPDATA%\agent-context` on Windows (or the user home
if `LOCALAPPDATA` is unset). Every command prints its resolved root to standard
error; Windows and WSL roots are separate unless explicitly configured to the
same accessible location. A project identity is portable; paths are optional
hints. For a shared Windows-profile test root see the
[plan protocol](plans/README.md#shared-windowswsl-test-location).

```bash
agent-context register --producer codex --vendor codex \
  --session "opaque session id" --project "git:https://example.org/team/repo.git" \
  --title "Loan validation" --status active
agent-context list
agent-context search "loan"
agent-context show acr_0123456789ab
agent-context validate
```

Use the ID returned by `register` with `show`; an unambiguous ID fragment also
works. Run `agent-context register --help` for optional path hints and notes.
The CLI returns zero when it finds no invalid records or operation errors,
one for invalid records or operation errors, and two for command-line usage
errors. List, search and validate report invalid
records rather than silently treating them as valid. Direct write failures are
nonzero: a calling adapter must handle them without blocking the host agent.
New records require same-directory hard-link support; unsupported filesystems
produce an error instead of risking an overwrite or incomplete visible record.

Readers take a private in-memory snapshot and release the source file before
parsing. They do not request registry locks. On Windows they permit compatible
read, write and delete sharing. If a file is unavailable because of a sharing
conflict, denied permission, or disappearance during a scan, list and search
warn and continue with other records; a warning can therefore indicate a
persistent access problem, not only a temporary lock. Validation reports an
unavailable count, and show emits no record when it cannot establish uniqueness.
Those cases return zero if there is no other error, so scripts must inspect
warnings and output for completeness rather than rely on exit status alone.
An external exclusive lock, permissions, an interrupted in-place write or a
network filesystem can still prevent or delay a read. A snapshot is not a way
to bypass such restrictions.

### Resume a session

From the native agent's intended working directory, run
`agent-context resume <registry-id>` with the ID from `search` or `list`. A
unique ID fragment also works. Use a record with an observed native session ID
and vendor `claude`, `codex`, or `copilot`. Install the matching CLI on
`PATH`. Windows requires a native executable, not a batch shim.

The registry releases its snapshot before handing the terminal to the native
CLI. It does not read the transcript, use the record's optional `resume` field,
or change directories. The vendor CLI handles authentication and opening its
own session. The registry never requests a picker, the latest session, or a
new session. Supply the full native ID in the record, not a saved display name
or native ID prefix that a vendor might resolve differently. Option-like IDs and
path-like values are rejected. A missing or ambiguous match prevents launch.
An invalid record anywhere in the scan also prevents launch and returns one.
An unavailable record by itself prevents launch with a warning and zero exit,
as with `show`.
After handoff, the native program's exit status is preserved.
See the [resume evidence](plans/archive/cli/results.md#native-cli-resume) for tested
versions and environments.

Run the offline tests from a checkout where PyYAML is installed:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

See [test and CI maintenance](docs/test-ci-coverage.md) for coverage, platform checks and review guidance.

The registry stores pointers, not transcripts. Do not put secrets or prompt
contents into records. Vendor IDs are opaque and recording one does not imply
that the vendor supports resume.

## Status

The reference CLI has passed its offline acceptance suite on local storage and
the selected Windows-profile WSL mount. Authenticated synthetic checks have
also exercised the three WSL CLI start hooks, Claude and Codex VS Code WSL
hooks, and Windows/WSL record visibility. See the [acceptance record](plans/archive/wsl-test/results.md)
for exact versions and remaining Copilot, desktop, VM and sync limitations.

## Acknowledgement

Some ideas here were taken from [Ponytail](https://github.com/DietrichGebert/ponytail) with great gratitude.
