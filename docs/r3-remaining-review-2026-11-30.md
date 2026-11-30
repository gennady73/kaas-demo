# Remaining R3 qualification and smallest next step

**Latest execution overlay:** corrected KCA and hostname checks now pass; seven security boundaries plus payload/quota remain nine items. See [current results and finite next list](r3-kafka-tls-live-results-2026-11-30.md). Earlier review text below is a historical snapshot, not a direction to repeat AUTH.

**Execution follow-up, 2026-11-30:** the subsequently authorized single [R3-02-AUTH attempt passed](r3-auth-run-result-2026-11-30.md), with zero topic data and all original Jobs unchanged. The proposal/status below is the earlier review snapshot; AUTH publication and that one case are no longer pending. Other nine C6 boundary cases and broader qualification remain open.

Reviewed offline on 2026-11-30 against published `342ce48853c2220c4fa7a7f72ced445dbfcceb8c`, the current local progress overlay, original R3 plan, C3 finite exit matrix, C6 gap review and existing disabled AUTH run package. No live access, tests, source compilation, build, sync, deployment, Job changes or Kafka requests occurred. This review authorizes no execution; the later user request authorizes publication of this review and the disabled AUTH package.

## Position

R1 and bounded R2 remain complete for their recorded scope. The selected shared sandbox solution has reached first healthy deployment. The four-role Registry checks and bounded Avro compatibility/lifecycle-state checks now pass. c5-denied profile completion and eight no-role denials are recorded; deletion405 has a confirmed configuration cause. Owner explicitly selected keeping deletion disabled; the retained two artifacts/three versions are not an unresolved cleanup task for this scope.

The original R3 plan contains historical PLANNED/NOT_EXECUTED labels. Use later dated evidence and progress overlays to interpret those labels; do not restart completed work from that snapshot. No new qualification cases are introduced here.

| Existing R3 item | Already established | Remaining claim or action |
|---|---|---|
| R3-00 auditor assurance | Offline fixes/regressions and sealed R2 re-audit complete | Reuse evidence; no further campaign needed for unchanged source. |
| R3-10/11 evidence and deadline containment | Existing offline coverage reviewed and gaps covered | Actual live failure containment remains unqualified only for a selected future runtime that needs that claim; no universal repeat-suite prerequisite. |
| R3-01 configuration/authority/GitOps | Offline contracts, R1/R2 controls and later owner Argo visibility correction recorded | Selected lifecycle/revocation and unprivileged authority enforcement beyond the admin-owned sandbox remain scoped claims, not reasons to repeat bootstrap. |
| R3-02 Kafka trust/auth/network | R2 positive paths/eight negative cases reused; finite C6 gap review and AUTH source compilation/40 offline cases complete | The prepared wrong-password AUTH case has not run. Other uncovered CA/hostname/network/admin/Secret-authority cases remain in the existing finite matrix. Registry no-role403 does not close Kafka authentication cases. |
| R3-03 monitoring/support/custody | Collection activated; persistent 4PVC/24Gi, 24h metrics; owner/custodian and seven-day evidence/second-copy policy selected | Dashboard-visible live rule evaluation/actionable signals not demonstrated. External email delivery remains deferred, not a hidden blocker; do not send email. Existing approval permits dashboard evaluation but does not prove rules are deployed. |
| R3-04 payload | Historical smoke path includes2MiB | New tenant-path/current release payload claim needs an applicable capable adapter and bounded reconciliation. The 2TB profile's up-to10M envelope remains separate from the current3MiB protocol ceiling. No claim-check implied. |
| R3-05 quota/fairness | Tenant quota configuration exists | Measured throttle/fairness/overload behavior remains unqualified. Reuse current source; define the selected offered load/B-tenant impact limits before that bounded case, not before unrelated AUTH. |
| R3-06 Registry/OIDC | Deployment/login plus admin/writer/reader/no-role permissions, ownership, schema rejection/evolution and state transitions pass for tested cases; deletion remains disabled | Invalid audience/token negatives and selected persistence/restore, serialization/replay and outage claims are not covered by these HTTP tests. Group-wide reads do not demonstrate private tenant schemas; no broker-side schema enforcement claim. |
| R3-07 recovery/no loss | Runbooks/clock/accounting proposals prepared | Bounded Kafka restart/recovery evidence and inherited DEP-PERSIST-01 reference/owner/scope still needed for no-loss/3h qualification. Reuse inherited infrastructure durability rather than duplicate its campaign. |
| R3-08 continuity/capacity | Earlier stopped continuity run reconciled; source/plans available | Stopped run is not24hPASS. Final-stage24h100MB remains deferred;2TB and20TB qualification belongs to an appropriate target and budget, not this sandbox review. |
| R3-09 release/handoff | Existing runbooks/templates and configuration-specific evidence | Join the selected acceptance scope and applicable outstanding obligations into a release decision. Full production readiness is not inferred from healthy deployment or sandbox HTTP checks. |

Gravitino is cancelled; Helm and SMTP remain deferred. Dedicated deployments, outside-cluster client access and target VSAN/planned ODF require applicable release evidence if claimed; do not add them to the next shared-sandbox AUTH increment. No broker upgrades, new storage or repeated R2 run is needed for the proposed AUTH step.

## Status against the four requested qualification areas

| Requested area | Done | Still open |
|---|---|---|
| 1. Registry permissions, schema lifecycle and compatibility | **Complete for the bounded sandbox scope:** four roles, tested ownership restrictions, compatible/incompatible/invalid Avro handling, unchanged rejected-write state and deprecate/re-enable lifecycle. Deletion deliberately disabled. | Broader Registry audience-negative, restore, serialization and outage claims remain separate R3-06 obligations; no deletion-enabled claim. |
| 2. Security boundaries, payload limits and quotas | **Partial:** R2 scoped ACL denials, current Registry role checks, historical2MiB smoke path and offline AUTH assurance. Disabled metadata-only AUTH run package prepared and published. | Live uncovered Kafka trust/auth/network/authority cases; current tenant-path payload limits; measured quota throttling/fairness. |
| 3. Recovery/no loss and continuity/capacity | **Not qualified:** recovery/accounting plans and a reconciled user-stopped continuity run exist. | Controlled recovery/no-loss acceptance with inherited persistence evidence; completed24hcontinuity; target2TB/20TB capacity. |
| 4. Final release and operational acceptance | **Partial preparation:** first healthy deployment, monitoring collection, runbooks, owner/custody and rollback guidance recorded. | Applicable operational signals/failure behavior and final configuration-specific acceptance/release sign-off. No full production acceptance. |

## Smallest concrete next step

**Publish the already-prepared disabled AUTH run package** at `packaging/r3-auth-run-96b046d/`, with its scoped readiness/provenance documentation. It is included in this publication; source `96b046d` was already published. Review/publish the existing files rather than creating another planner, rebuilding a previously pinned image or rerunning the40offline tests. Existing readiness observations date to November27 and are historical, not fresh runtime proof. Include only applicable stale-observation refresh inside a later authorized execution step.

The next executable qualification increment after that is **one R3-02-AUTH metadata-only attempt**:

- Three cold phases: valid-before / wrong password / valid-after against the existing own topic and SCRAM identity.
- Zero application payload bytes; at most3metadata API calls,12Kafka protocol RPCs overall under the prepared source contract (not a wire-packet count).
- Client90seconds total,20seconds per phase; one new Job with120second deadline; no automatic retries.
- One transient Pod, requests100mCPU/256Mi, limits500mCPU/512Mi; no new PVC/operator/image build or broker rollout.
- Exact acceptance: own metadata succeeds, broker authentication rejection is typed/correlated, own metadata succeeds again; timely normal exit plus matching sanitized/exported evidence.
- Keep the four existing client Jobs suspended. No topic writes, deletion-policy change, credential/ACL weakening, external notification or broad security/load campaign.

This closes one existing security gap and does not constitute full R3-02 acceptance. The entire service is already deployed; this is qualification of a specific remaining behavior.

## Decisions needed

**None to finish this offline review.** Current no-tests instruction remains in force. Publication and later AUTH execution are separate actions; the user selected publication only. If selecting execution later, the needed decision is authorization for this one bounded new probe Job and its concrete window. Existing sandbox owner/custodian, source/image, zero-data budget and seven-day custody selections can be reused; do not ask to reselect them. Do not request unrelated production capacity/storage/fairness decisions as prerequisites for AUTH.

## Evidence references

- [Current progress overlay](../qualification/r3/progress.json): local contains additional earlier pending entries; not all are published.
- [Registry follow-up](registry-denied-delete-followup-2026-11-30.md) and [initial schema result](registry-role-schema-validation-2026-11-30.md).
- [R3 original plan](../qualification/r3/plan.json), [C6 finite security gaps](../qualification/r3/r3-02/README.md), [collection acceptance](../qualification/r3/r3-03/collection-activation-2026-11-27/README.md).
- [Disabled AUTH package](../packaging/r3-auth-run-96b046d/README.md), including exact profile/run bounds and historic readiness observations. The package is published alongside this review; it remains disabled.
- Coordinator workspace C3 finite exit matrix: `docs/testing/r3-c3-exit-matrix-2026-11-26/exit-matrix.json`; C3/C6/C7 handoffs under `docs/handoffs/`. They were inspected as saved evidence, not refreshed by contacting other chats.

Latest live protected-Job receipt remains2026-11-30T09:48:52UTC: all four suspended/active0, unchanged UIDs/resourceVersions. No new live state is asserted by this offline review.
