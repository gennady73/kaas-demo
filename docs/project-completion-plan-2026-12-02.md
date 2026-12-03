# Remaining project completion work

**Historical December2 plan.** The [December3 delivery plan](delivery-plan-2026-12-03.md) supersedes its active queue: R3-08 sandbox continuity is suspended by owner direction and retained for the real environment.

The shared sandbox launch is complete. Three R3 qualification areas remain after the scoped R3-05 pass; the Orders-to-Warehouse story does not introduce another acceptance gate. No passed security, payload or Registry case needs repetition merely to close the current queue. This plan authorizes no deployment, test traffic, overnight workload or disruptive action.

## Finish the selected sandbox qualification

| Order / area | Implementation or execution still needed | Completion evidence |
|---|---|---|
| 1. R3-05 quota/fairness — scoped PASS | Completed one bounded follow-up after monitoring activation; all new Jobs are held. No additional quota run is scheduled. | [Result](r3-05-quota-followup-result-2026-12-02.md):3986 originals reconciled; typed Produce/Fetch byte throttling observed, Request utilization sampled below5% with undefined throttle averages retained; B p95 12–15ms. Production capacity and arbitrary client-ID behavior remain outside this bounded claim. |
| 2. R3-07 recovery/no loss | Obtain DEP-PERSIST-01 supplying owner, scope and applicable storage-survival evidence. Select the recovery coverage claimed for this release and approve exact restart variants/window/restoration. Execute and reconcile the approved scenarios. A single-broker restart can be the smallest first scenario, but cannot qualify rolling/full-cluster/infrastructure restarts. | Acknowledged/ambiguous/received/durably processed/committed sets and offsets, retained lag/catch-up margin, restored health and measured recovery against the three-hour target for each claimed scope. Reuse inherited infrastructure evidence rather than duplicate destructive storage tests. |
| 3. R3-08 continuity | Select an uninterrupted sandbox window and prepare/approve the final24-hour/100MB continuity run using the corrected runner/collector and existing custody contract. | Full24-hour producer/consumer progress and error/accounting evidence, final message/offset reconciliation and exported checksummed evidence. The previous stopped run is not a24hPASS. |
| 4. R3-09 acceptance | Consolidate R3-05/07/08 outcomes, exact deployed pins/limits and selected operational scope; refresh the release handoff and obtain owner acceptance. | An explicit sandbox release decision, including any exclusions, runbooks, recovery responsibilities and evidence custody. Retain the accepted owner-led/no-backup/email-deferred sandbox model; do not invent staffed support or a production SLA. |

The immediate next item is **R3-07 recovery coverage**: reuse the inherited DEP-PERSIST-01 evidence and select/approve the exact bounded scenario. No recovery restart or continuity workload is authorized by the quota follow-up.

R3-05's original value-versus-protocol mismatch was resolved using the existing source-backed lower bound plus newly captured typed broker gauges. The frozen old auditor remains INCONCLUSIVE under its old value-only check; the new scoped result records the explicit combined evidence. Positive Request-quota enforcement was not separately stress-tested, and undefined averages were not imputed to zero. No previous capsule is relabeled PASS.

R3-08 needs an actual24-hour window. A small sandbox continuity pass cannot establish TB throughput, storage survival or all restart categories. Release acceptance can explicitly select a limited sandbox scope; excluded requirements remain open rather than being relabeled PASS.

## Additional product demonstrations, separate from R3 acceptance

| Capability | What remains | Scope |
|---|---|---|
| Joined Orders-to-Warehouse example | Freeze an event/schema contract and existing-tenant resource mapping, prepare schema-aware producer/consumer code, Registry machine-identity/trust delivery and durable processing receipts; later run a separately approved tiny demonstration. | Demonstrates the whole service experience. The raw-value Kafka and Registry results do not already prove this integration. |
| Tenant-specific Argo visibility | Map delivered SSO/Keycloak tenant groups to project-scoped Argo roles, keep owner-only manual sync and verify each tenant's visible Applications. | Proposed; not deployed. Current Registry roles do not grant Kafka or Argo rights. |
| General developer handoff | Package exact non-secret connection/topic/group/schema settings and secure credential/CA references into a reusable onboarding example. | Existing sandbox harness delivery is the foundation; a custom portal is not required. |

These capabilities should be selected explicitly for the next product increment. They do not silently enlarge the current R3 scope. Registry artifact isolation, hostile Kubernetes tenant isolation and delegated operations must also be qualified if those broader tenant claims are selected.

## Full target / production completion is a separate scope

A production/full-SRS claim still requires the appropriate disconnected OpenShift target, verified versions/images/internal Git and image/operator supply, applicable VSAN/plannedODF persistence/migration evidence, agreed support/security/client connectivity and actual resource/topology assessment. Both shared and dedicated-per-tenant modes are SRS requirements; the current shared sandbox does not qualify dedicated mode. Outside-cluster clients need reachable advertised Kafka endpoints and network/trust qualification; public Registry/Argo routes do not supply that listener.

Capacity must be measured for the selected alternative of2TB/day or20TB/day with its payload distribution, under an approved target/budget. The alternatives are not additive and the100MB continuity run does not prove either. Preserve six-hour retention, the no-loss objective and three-hour recovery target; complete or explicitly exclude unexecuted scenarios for the claimed release rather than infer them from resource readiness.

No Gravitino, Helm migration, email activation or Kafka OAuth integration is added as a prerequisite for the accepted sandbox release. Existing cancelled/deferred selections remain intact.
