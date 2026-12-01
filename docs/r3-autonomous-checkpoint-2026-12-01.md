# Autonomous R3 checkpoint — December 1, 2026

The independent NET-K case is now qualified for its scoped boundary. The original NET-H attempt is inconclusive, its collector defects are corrected offline, and a revised packet is prepared disabled. No full service release or production acceptance is claimed.

The owner allowed continued constrained work from 08:59:19 to 10:59:19 UTC. Work completed within that allowance; no background continuation, recurring automation or workload is armed. The original NET-H one-attempt instruction and no-topic-data/deletion/external-notification boundaries remain effective. Commit/push was not requested for this increment; all results remain local against 40868097f633d2b095ae87448e5c6042f8043d26.

| Work | Result and evidence |
|---|---|
| NET-H first sequence | INCONCLUSIVE. Only first permitted phase started; missing canonical result after collector error and Job suspension. Negative/final phases not started, no retry. [Report](r3-net-h-inconclusive-result-2026-12-01.md). |
| New collector regressions | Seven metadata/OVSDB and three abbreviated-stage-hint cases PASS. Earlier 15 observer tests and completed runtime suites not repeated. [Helper evidence](../packaging/r3-network-boundary-probe/evidence/collector-fixes-2026-12-01/result.json); [stage-hint evidence](../packaging/r3-network-boundary-probe/evidence/stage-hint-fix-2026-12-01/result.json). |
| NET-K first sequence | PASS_SCOPED_NET_K. Connected (3 ms), timeout (5,006 ms), connected (93 ms); complete sequence 198.983 seconds. Source egress allowed; intended broker ingress deny corroborated in installed OVN/OpenFlow. Zero application writes/Kafka protocol. [Report](r3-net-k-result-2026-12-01.md). |
| Authority/support/monitoring | Seventeen new sensitive authorization decisions denied for actual probe SA, no Secret contents/token issuance. Ten Apps and Kafka healthy; current monitoring collection verified, historical visibility gap recorded without outage-cause inference. [Report](r3-readonly-readiness-2026-12-01.md). |
| Revised NET-H | [v2 packet](../packaging/r3-net-h-v2/README.md) disabled; source frozen, corrected metadata guard included, authority/target/window pins unset. No revised attempt. |
| Operations inputs | Four new copied C7 records checked once each: no local contradictions, all OPEN/DRAFT; incident INCONCLUSIVE. [Evidence join](../qualification/r3/c0-operations-join-2026-12-01/README.md). Unknowns remain explicit, not fabricated approval or zero recovery counters. |

## What can happen next

The smallest concrete zero-data action is publication/pinning and selection of the revised NET-H v2 sequence. No full new architecture review or repetition of passed security cases is needed. The original unsuccessful capsule remains immutable. Publication alone would neither deploy nor run it.

The full SECRET claim cannot be closed using an invented tenant identity. The accepted owner-run sandbox remains usable with hostile Kubernetes tenant isolation explicitly not claimed. Selecting an actual tenant principal/admission contract is needed only to broaden that claim.

Payload and quota qualification require topic-data scope and a capable bounded adapter. The frozen R2 runner is intentionally fixed to 1,000-byte values and its small budget; do not silently loosen it. Recovery needs selected restart/stop criteria and inherited persistence reference. Final 24-hour continuity and production capacity are separate campaigns. These actions were not enabled by a general instruction to continue while sending no Kafka topic data.

Operational records now contain current observed fields. Remaining OPEN checker paths include actual review/retention disposition/legal hold/failure-domain information and unselected alert/recovery fields; checker path counts are not new project tasks or automatic approval gates. Retain accepted seven-day/shared-workspace/no-backup choices without claiming a separate-site backup or notification delivery.

## Evidence custody and stop state

Sealed capsules are under `qualification/r3/r3-02/{net-h-run-2026-12-01,net-k-run-2026-12-01,autonomous-readonly-2026-12-01}/`. Exact exported copies and validation receipts are in the coordinator workspace `docs/reviews/`. At least seven-day custody is selected; no automatic deletion. Their SHA256 manifests attest saved file identity, not an independent reviewer, wire capture or a cryptographic signature.

Latest saved closeout: all 18 named qualification Jobs suspended/active zero; original four R2 clients unchanged. No producer/consumer run, topic value, explicit deletion/prune, upgrade or external notification. API/HTTPS sessions used verified CAs and memory-only credentials, now closed. Narrow NET-K namespace/image-layer grant and suspended resources are retained under disabled cleanup. No new resource is needed merely to retain this evidence.

Full remaining disposition is in [qualification status](r3-qualification-status-2026-12-01.md). No percentage completion is inferred from probe counts, and no further runtime action is armed.

## Subsequent publication instruction

The owner subsequently requested committing and pushing this checkpoint: NET-K results, collector corrections, regression sources, disabled NET-H v2 and related evidence/documentation. This publication reuses saved receipts, runs no tests or cluster commands, and changes no Job/deletion/data-plane state. Earlier local/unpublished labels in sealed capsules describe their original acquisition state; their bytes remain unchanged. The owning publication commit supplies the immutable version for the disabled v2 packet; its activation pins/authority remain unset.
