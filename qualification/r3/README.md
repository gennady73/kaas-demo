# Read the current R3 position

**December 2 quota update:** [One bounded R3-05 follow-up passed](../../docs/r3-05-quota-followup-result-2026-12-02.md) for the selected sandbox scope:3986 records reconciled, typed Produce/Fetch throttling observed, tenant-B p95 12–15ms, all Jobs held. Earlier partial/INCONCLUSIVE receipts remain historical. Recovery (R3-07), final continuity (R3-08) and release acceptance (R3-09) remain. No workload is armed. Raw auditor verdicts remain INCONCLUSIVE for both runs; the scoped PASS is the explicitly separate combined assessment. See the [verdict index](r3-05/README.md).

The **shared sandbox is launched**. Start with the [launch handoff](../../docs/sandbox-launch-handoff-2026-12-01.md) and [qualification summary](../../docs/r3-qualification-status-2026-12-01.md).

`plan.json` is the frozen November 26 plan. Its PLANNED_NOT_EXECUTED labels and creation-time blockers are historical, not a current queue. `progress.json` preserves those phases and later exact receipts. Use **current_case_dispositions** for a current interpretation of all twelve original plan IDs; this mapping adds no cases or tests and arms no execution.

Completed offline assurance (R3-00/10/11), owner contracts (R3-01), nine scoped runtime security results plus read-only SECRET review (R3-02), collection activation (R3-03) and bounded Registry acceptance (R3-06) must not disappear behind old preparation labels. Their claim limits remain explicit: offline is not live fault proof, policy review is not hostile tenant isolation, collection is not alert delivery, and deletion-disabled Registry acceptance is not deletion-enabled lifecycle.

Remaining work after launch is finite: applicable payload/quota evidence, selected recovery/no-loss, final continuity/target capacity and operational/release acceptance. Broader hostile Kubernetes tenant isolation is not claimed for the accepted owner-run sandbox. The bootstrap import-status exception is visible separately from current runtime health. No full-service release is signed off, no test traffic is active, and no prior passing case is scheduled to repeat merely because this index was added.
