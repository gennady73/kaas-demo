# Qualification status — December 1, 2026

**R3-05 offline measurement supplement:** the original partial checkpoint remains published743ca8d. [Source-backed accounting review](r3-05-measurement-review-2026-12-01.md) explains the value/protocol units mismatch; a conservative fully-contained10s lower bound is690584bytes. This does not isolate byte/request quotas or promote the original result. The disabled next step is120sread-only metric availability,zero data. Recovery/continuity wait for the restored sandbox. [Presentation and remaining work](r3-remaining-and-presentation-2026-12-01.md).

**R3-05 partial checkpoint:** [bounded result](r3-05-bounded-result-2026-12-01.md): 3,983 originals fully reconciled, zero final lag; tenant B p95 12 ms throughout A throttling. Full quota-pressure qualification remains inconclusive. Canonical profiles remain disabled and all client Jobs were suspended at closeout. This publication performs no tests or sandbox operations.

**Latest R3-04 result:** [PASS for selected2MiBtenantpath](r3-04-qualified-2026-12-01.md):8ACK/8verifiedreceipts/8commits,zero final lag,33.309s whole-client bound. Prior four pending values reconciled separately; earlier incomplete run preserved. Quota fix publishedf0d4bb7; all clients suspended.


**Dashboard-only activation complete:** [postmaintenance result](r3-dashboard-activation-2026-12-01.md) verifies9recording expressions through one scoped manual sync,11manualAppsSyncedHealthy and original4clientJobsunchanged/suspended. No alert/receiver,test,data,delete or broker rollout. Collection/dashboard capability is active;broader operational-response/production coverage is not inferred. Source8dffad4rules unchanged;wrappera7470afpublished;result/statusupdateslocal.


**Maintenance-window offline completion:** [six-area package](r3-maintenance-offline-2026-12-01.md) now includes recording-only monitoring, size-capable native/payload candidate, finite quota diagnostics, recovery drafts, continuity re-entry and current release matrix. Local checks/compile passed; no sandbox request, image build, live test or Kafka data. All deployment/execution flags remain false. Live qualification remains open; quota concurrent runtime/criterion and inherited recovery inputs are not invented. The environment is owner-reported unavailable, so previous Ready observations are historical. See the later [publication/authentication addendum](r3-maintenance-publication-2026-12-01.md): API authentication and four suspended Jobs refreshed without changing resources or running tests.


**The sandbox launch milestone is met.** The [current launch handoff](sandbox-launch-handoff-2026-12-01.md) records running services, intentionally held test traffic and the subsequently [resolved bootstrap status exception](keycloak-import-status-resolution-2026-12-01.md). This page tracks later qualification; its remaining cases are not a reason to repeat deployment or passed tests merely to inspect the control UIs.

The shared sandbox is deployed. R1 tenant configuration, bounded R2 producer/consumer qualification and Registry role/schema checks are complete for their recorded scopes. Nine security cases now have scoped passing evidence: AUTH, KCA, KHOST, META, ADMIN, HCA, HHOST, NET-K and NET-H. Completed checks are reused rather than repeated.

**Selected sandbox payload R3-04 is complete. Quota R3-05 remains open; the broader hostile-tenant SECRET claim is unqualified outside the accepted owner scope. Recovery, continuity/capacity and operational release remain separate.**

| Item | Current result | Smallest remaining action |
|---|---|---|
| SECRET — Kubernetes credential/workload authority | Read-only review now complete for actual harness/sink SAs: 194 sensitive denials and 4 nonsecret controls; trusted mounts/controller access documented. Broader hostile tenant boundary remains OPEN/NOT_CLAIMED for accepted owner scope. | Preserve the accepted trusted-owner sandbox claim. To claim hostile Kubernetes tenant isolation, select the actual tenant principal and admission/ownership boundary, then assess its access paths. Probe-SA evidence cannot substitute for it. |
| R3-04 — payload limits | **PASS selected sandbox scope:**4×2MiB+4controls,8ACK/receipt/commit,zero lag,33.309s. | No remaining2MiBtenant-path case. See [qualified result](r3-04-qualified-2026-12-01.md);10M/productioncapacity remain separate. |
| R3-05 — quotas/fairness | **Partial:** 3,983 admitted originals reconciled, zero lag, B p95 12 ms across all phases while A throttled. Offline review explains the original value/protocol accounting mismatch. | Read-only availability of typed Produce/Fetch/Request quota metrics first. Exact byte/request attribution remains open; no new data run is armed. |

[NET-H v2 passed once](r3-net-h-v2-result-2026-12-01.md) from published fb95764, with actual paired controls and intended sink-ingress deny corroboration. The original inconclusive attempt is preserved. The source [v2 packet](../packaging/r3-net-h-v2/README.md) stays disabled; its separately authorized runtime copies completed and are suspended. No next case is armed.

The [SECRET read-only review](r3-secret-boundary-review-2026-12-01.md) is complete for the actual current workload identities. Broader hostile tenant isolation remains a conditional scope gap, not another arbitrary probe to repeat. The accepted trusted-owner sandbox can retain that broader claim as NOT_CLAIMED. The owner subsequently authorized bounded sandbox tests. Payload R3-04 is now complete for its selected scope; quota R3-05 remains separate. Original R2 Jobs stay suspended, with approval still required for disruptive changes, budget increases, deletion or external notifications.

## Completed autonomous increment

- [NET-K passed](r3-net-k-result-2026-12-01.md): permitted/forbidden/permitted TCP observations on one broker, with installed source-egress allow and destination-ingress drop corroboration. No Kafka protocol requests or application writes. Physical/OVN replay is representative installed-flow analysis, not captured packets.
- [Original NET-H attempt was inconclusive](r3-net-h-inconclusive-result-2026-12-01.md): evidence loss is preserved; no timeout or unavailable result is promoted to PASS. The collector fixes passed seven metadata/OVSDB and three stage-hint regressions, run once; earlier successful suites were not repeated.
- [Read-only refresh](r3-readonly-readiness-2026-12-01.md): Kafka Ready, ten KaaS Argo CD Applications Synced/Healthy with automatic sync off, three monitoring targets fresh, five gauge families and four monitoring PVCs Bound/24 GiB. That earlier read-only refresh recorded 18 named qualification Jobs suspended; the later NET-H v2 closeout records 21, including the unchanged original four R2 clients.
- [Four copied operational records](../qualification/r3/c0-operations-join-2026-12-01/README.md) join actual support, monitoring, incident and custody evidence. Existing local checker reports no contradictions; records remain DRAFT/OPEN, not release approval. Original C7 forms/templates remain unchanged.

## Broader qualification and release

**Recovery/no loss:** selected restart/recovery and record/offset reconciliation remain unqualified. Reuse the supplying project's DEP-PERSIST-01 owner/evidence reference rather than duplicate its infrastructure-survival campaign. Preserve the no-loss/three-hour recovery objective and six-hour retention; retention itself does not establish no loss.

**Continuity/capacity:** the earlier 100 MB run was owner-stopped and reconciled, not a 24-hour PASS. Final continuity remains. Production 2 TB/20 TB capacity requires its appropriate target and budget; it cannot be accepted from this sandbox's low-volume work. Passive monitoring retained a roughly 17-hour visibility gap. That is not proof of maintenance, broker outage, data loss or a successful continuity run.

**Operations/release:** runbooks, rollback guidance, owner/custody and monitoring collection are available. Rule evaluation/actionable-signal evidence and selected acceptance inputs remain to be joined for service release. No Kafka-namespace PrometheusRules were present in the refresh. SMTP/email remains explicitly deferred; no notification test is required merely to preserve that decision. A shared-workspace second copy is not an independent failure-domain backup.

No new preference is needed merely to retain the accepted owner-run sandbox, deferred email/Helm and cancelled Gravitino scope. Later data, fault, revised probe or full-release actions require their applicable concrete scope; no SRS obligation is silently waived. Target VSAN/ODF persistence and production support are not established by the observed AWS gp3 sandbox.

## Current preservation and publication

The latest NET-H v2 closeout records all **21 named qualification Jobs suspended/active zero**, with original 18 UID/resourceVersions unchanged, including all four R2 clients. Sink Deployment spec/generation, Ready state, Pod/Service binding and all pre-existing policy specs/resourceVersions are preserved. Only the three new v2 ServiceAccount/immutable ConfigMap/egress-policy/Job bundles were created. No new namespace, RBAC, PVC or image. No explicit deletion/prune, external notification, producer/consumer run or Kafka topic data. The credential-bearing memory-only session is closed and no further action is armed.

The source SB flow was absent at a later postcompletion lookup. Its failed read is preserved; source admission is corroborated by its exact full NB predicate in the captured OVN trace and matching installed OpenFlow cookie. Destination deny independently maps through the retained SB/NB stage hint. No missing full source SB UUID, packet capture, ephemeral port or attributed counters are fabricated, and no connection was repeated.

The previous autonomous checkpoint and source package were published at **fb957648dafdb0cb7b93b32507afa81fe11ec2a8**; all 340 changed blobs were verified. The owner has authorized publication of the new NET-H v2 result, sealed capsule and this qualification update; the owning commit is verified in the coordinator publication receipt. Earlier sealed acquisition-time labels and counts remain historical. No tests or source packages were changed by publication. The original stopped v1 Pod was removed by the Job controller; its inconclusive result is not erased by the successful v2 sequence.

See [NET-H v2 report](r3-net-h-v2-result-2026-12-01.md) and [autonomous checkpoint](r3-autonomous-checkpoint-2026-12-01.md). Full release remains unqualified; probe counts do not imply a project-wide completion percentage.

## Latest read-only credential/workload review

Current harness/sink API authority checks match expectations, including exact named references; Argo wildcard Secret reads and intended operator capabilities are retained as trusted control-plane boundaries. No hostile tenant identity or per-tenant mount/SA-selection policy was invented. No extra preference is needed merely to retain the accepted owner-run sandbox. All21namedJobs remain suspended/unchanged, deletion disabled; no workloads, Secret reads or Kafka topic data. The owner authorized publication of the [review](r3-secret-boundary-review-2026-12-01.md), sealed capsule and this qualification update; the owning commit is recorded in the coordinator publication receipt. Existing nine runtime security passes remain scoped; this read-only assessment is not a tenth hostile-isolation PASS.
