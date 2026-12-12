# Instructions for agents working in this repository

## Project boundary

Implement a local-first session registry. Do not silently expand the project
into a transcript store, a vector-memory system, an MCP server, or a universal
agent runtime.

## Working rules

- Read `DESIGN.md`, the active specification in `specs/`, and the relevant plan
  in `plans/` before changing behavior. Follow [the plan execution protocol](plans/README.md)
  for dependencies, parallel file ownership, integration, and evidence.
- Keep v0 dependency-free where practical. A CLI must function without network
  access, a daemon, or a model call.
- Preserve failure-open behavior: registration and enrichment failures must
  yield a useful warning/status, not prevent the caller's real work.
- Treat vendor session IDs and URLs as opaque strings. Never claim a pointer is
  resumable without testing that vendor's supported mechanism.
- Maintain short, Windows-safe paths and filenames. Test behavior on paths with
  spaces and use explicit UTF-8 text handling.
- Add test cases for every schema, filename, validation, or search rule.
- Record a durable non-obvious finding in `MEMORY.md`; put design decisions in
  `DESIGN.md` or a spec instead.
- When the user says "PR it" or runs `/prit`, that is authorization to push the current branch,
  open a PR, merge it and delete the merged branch (see `docs/prit.md`). It does not cover other
  branches, force-push or a new remote.

## Change discipline

Update the relevant specification and plan when their commitments change. Do
not introduce generated indexes or a central lock file unless a design record
explicitly justifies the tradeoff.

<!-- BEGIN SHARED IMPLEMENTATION RULE -->
## Implementation rule

Before planning or changing code, confirm the need and trace the callers and data. Choose a solution in this order: existing repository code, standard library or platform features, installed dependencies, then a small complete implementation. Justify each new dependency, abstraction or option with a current requirement. Remove obsolete code when the contract permits it. Preserve security, accessibility, validation, error handling, correctness and effective tests.
<!-- END SHARED IMPLEMENTATION RULE -->

See [test and CI maintenance](docs/test-ci-coverage.md) for test ownership and verification.
