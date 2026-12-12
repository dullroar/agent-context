# Review decision record

Status: **pending fresh read-only review**. No finding or approval is implied.

- Base: `00261ee30a5961a57372111a4b287185cc2c2a61`.
- Current committed head before this guidance draft: `48e31df` (resolve to the final exact revision when the snapshot is fixed). Scope includes the baseline, measured no-change decision, assertion ownership, maintenance guidance and review skill. The working-tree draft must also be included explicitly if reviewed before commit.
- Review inputs: repository rules and design, active specification and plan, patch, baseline, assertion and reuse records, and local and hosted evidence. Reviewer gets read-only access and no publication credentials.
- Prior decision: retain product code and tests; measured repeated sample parsing is approximately 16 ms per focused run versus 8–9 s full-suite wall time, with process-tree and opt-in limits documented in the baseline. No assertion was removed.
- Review rounds, verified findings, repairs and decisions: pending. Record each material finding with invariant, location, reproducible evidence, consequence, smallest repair and verification. Carry decisions forward; reopen only on new evidence. Run affected checks after repairs and retain unresolved findings.
- Skipped or outstanding: fresh review, exact final-candidate hosted checks, Windows/shared-mount and opt-in vendor/real-agent checks. Previous evidence is not proof for the final candidate. See the baseline for the 15 observed offline skips and their reasons.
