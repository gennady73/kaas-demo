# R3-05: read the assessment and raw audit separately

**Current scoped disposition: combined-review PASS; raw auditor INCONCLUSIVE.** The unchanged auditor did not return PASS for either run. The December2 follow-up's scoped acceptance uses the explicit combination of its journal/offset/fairness audit, source-backed protocol-pressure calculation and newly captured typed broker metrics. This is a coordinator combined assessment, not an independent C3 auditor sign-off or full release acceptance.

Use [current-assessment.json](current-assessment.json) as the case-level entry point and the [follow-up report](../../../docs/r3-05-quota-followup-result-2026-12-02.md) for the scope and limitations. Do not treat an individual historical `audit.json` as the current case-level disposition.

| Record | Verdict | Meaning |
|---|---|---|
| [December1 run/audit.json](run-2026-12-01/audit.json) | INCONCLUSIVE_SCOPED_QUOTA_DIAGNOSTIC | Original run:3983 messages reconciled; attribution/pressure gap remained. No retrospective PASS. |
| [December2 followup/original-audit.json](followup-2026-12-02/original-audit.json) | INCONCLUSIVE_SCOPED_QUOTA_DIAGNOSTIC | Same unchanged auditor applied to the new run. Integrity/offset/fairness evidence is usable, but the historical value-only pressure/attribution criterion remains unsatisfied. |
| [December2 followup/result.json](followup-2026-12-02/result.json) | PASS_SCOPED_SANDBOX_QUOTA_FAIRNESS | New combined assessment:3986 originals reconciled; corrected protocol lower bound plus typed Produce/Fetch throttling; tenant-B p95 12–15ms. |

The combined assessment source is [r305-followup-audit.py](followup-2026-12-02/observer-scripts/r305-followup-audit.py). It preserves the raw auditor output separately and explicitly adds [typed-review.json](followup-2026-12-02/typed-review.json) and [protocol-pressure-supplement.json](followup-2026-12-02/protocol-pressure-supplement.json). No existing audit, result or sealed fingerprint is rewritten by this index, and no auditor/test is rerun to publish it.

No positive Request-throttle sample was observed; undefined averages remain undefined, not zero. Sampled gauges do not prove per-request exclusive causality. The scoped acceptance does not qualify production capacity/SLOs, arbitrary distinct client-ID behavior, recovery, continuity or release acceptance. All execution controls remain held; this index arms no workload.
