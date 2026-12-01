# Qualification status — December 1, 2026

The shared sandbox is deployed. R1 tenant configuration, bounded R2 producer/consumer qualification and Registry role/schema checks are complete for their recorded scopes. Eight security cases now have scoped passing evidence: AUTH, KCA, KHOST, META, ADMIN, HCA, HHOST and NET-K. Completed checks are reused rather than repeated.

**Four items remain in the security/payload/quota area. This is not a count of all remaining project obligations.**

| Item | Current result | Smallest remaining action |
|---|---|---|
| NET-H — sink network boundary | First attempt INCONCLUSIVE: collector stopped the first permitted control; canonical result unavailable. Negative and final control never started. | Corrected helper has ten new passing regressions shared with NET-K. A revised v2 packet is prepared disabled. Publish/pin and explicitly select one revised sequence; do not reuse or overwrite the failed attempt. |
| SECRET — Kubernetes credential/workload authority | Scoped probe-principal reviews pass; 17 additional sensitive decisions denied for the new network source. Full tenant boundary remains OPEN. | Preserve the accepted trusted-owner sandbox claim. To claim hostile Kubernetes tenant isolation, select the actual tenant principal and admission/ownership boundary, then assess its access paths. Probe-SA evidence cannot substitute for it. |
| R3-04 — payload limits | Historical 2 MiB smoke evidence; disabled eight-record proposal below 10 MB. | Use a capable tenant-path adapter and selected topic-data scope. Frozen R2 implementation deliberately limits values to 1,000 bytes; enabling another profile is insufficient. Reconcile delivery and limit behavior. Up-to-10M target workload remains distinct from the sandbox's 3 MiB protocol ceiling. |
| R3-05 — quotas/fairness | Quotas configured; disabled bounded diagnostic proposal. | Select same-broker/leader placement, offered load and measurable fairness criterion; implement the bounded adapter and obtain topic-data scope. Configuration alone does not prove throttling or fairness. |

The smallest live increment is the **revised NET-H v2 sequence**, after publication/pinning and explicit selection. It needs no Kafka data, new image, namespace, PVC or RBAC. Its [disabled packet](../packaging/r3-net-h-v2/README.md) preserves the original unsuccessful evidence and the one-attempt/no-retry stop rules. It has not been deployed or run. No next case is armed.

## Completed autonomous increment

- [NET-K passed](r3-net-k-result-2026-12-01.md): permitted/forbidden/permitted TCP observations on one broker, with installed source-egress allow and destination-ingress drop corroboration. No Kafka protocol requests or application writes. Physical/OVN replay is representative installed-flow analysis, not captured packets.
- [NET-H remains inconclusive](r3-net-h-inconclusive-result-2026-12-01.md): evidence loss is preserved; no timeout or unavailable result is promoted to PASS. The collector fixes passed seven metadata/OVSDB and three stage-hint regressions, run once; earlier successful suites were not repeated.
- [Read-only refresh](r3-readonly-readiness-2026-12-01.md): Kafka Ready, ten KaaS Argo CD Applications Synced/Healthy with automatic sync off, three monitoring targets fresh, five gauge families and four monitoring PVCs Bound/24 GiB. All 18 named qualification Jobs suspended/active zero, including the original four R2 clients.
- [Four copied operational records](../qualification/r3/c0-operations-join-2026-12-01/README.md) join actual support, monitoring, incident and custody evidence. Existing local checker reports no contradictions; records remain DRAFT/OPEN, not release approval. Original C7 forms/templates remain unchanged.

## Broader qualification and release

**Recovery/no loss:** selected restart/recovery and record/offset reconciliation remain unqualified. Reuse the supplying project's DEP-PERSIST-01 owner/evidence reference rather than duplicate its infrastructure-survival campaign. Preserve the no-loss/three-hour recovery objective and six-hour retention; retention itself does not establish no loss.

**Continuity/capacity:** the earlier 100 MB run was owner-stopped and reconciled, not a 24-hour PASS. Final continuity remains. Production 2 TB/20 TB capacity requires its appropriate target and budget; it cannot be accepted from this sandbox's low-volume work. Passive monitoring retained a roughly 17-hour visibility gap. That is not proof of maintenance, broker outage, data loss or a successful continuity run.

**Operations/release:** runbooks, rollback guidance, owner/custody and monitoring collection are available. Rule evaluation/actionable-signal evidence and selected acceptance inputs remain to be joined for service release. No Kafka-namespace PrometheusRules were present in the refresh. SMTP/email remains explicitly deferred; no notification test is required merely to preserve that decision. A shared-workspace second copy is not an independent failure-domain backup.

No new preference is needed merely to retain the accepted owner-run sandbox, deferred email/Helm and cancelled Gravitino scope. Later data, fault, revised probe or full-release actions require their applicable concrete scope; no SRS obligation is silently waived. Target VSAN/ODF persistence and production support are not established by the observed AWS gp3 sandbox.

## Preservation and publication

All live sessions are closed. Existing Job identities/versions, Kafka configuration, Argo CD pins and pre-existing policies were preserved as recorded. The stopped NET-H Pod was removed by the Job controller; no explicit delete/prune was performed. New NET-K namespace, narrow single-image grant and suspended probe resources remain; cleanup is not enabled. Deletion and external notifications remain disabled. No producer/consumer run or Kafka topic data was sent during this increment.

This updated status and the autonomous increment are local/unpublished against repository baseline 40868097f633d2b095ae87448e5c6042f8043d26. Earlier dated plans/results retain their historical counts and outcomes. See [autonomous checkpoint](r3-autonomous-checkpoint-2026-12-01.md) for the finite disposition and evidence index.

The subsequent owner instruction authorizes publication of this checkpoint only. Saved acquisition-time local/unpublished labels are historical; publication does not activate the disabled packet or repeat any test. The immutable owning Git commit and remote blob verification are recorded in the coordinator publication receipt.
