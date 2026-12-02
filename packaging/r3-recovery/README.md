# Disabled smallest R3-07 recovery case

**Prepared offline; not execution-ready and not executed.** No tests, live discovery, Job changes or fault actions were run. `selection.disabled.json` keeps every deployment/workload/test/fault gate false. It is outside active GitOps roots. There is no runnable restart command or Job to accidentally arm.

## Reviewed evidence

`evidence/inherited-persistence-review.json` indexes the inspected C1/C3/C4/C7 handoffs, SRS, prior recovery contracts, saved storage observations and successful R3-05 receipts, with file hashes/source revision. No applicable supplying-project DEP-PERSIST-01 report/sign-off was located in those available records. Its project, accountable owner, requirement/version, covered failures and volume applicability remain OPEN. The user's statement that another project supplies data survival remains an inherited requirement; it is not independently validated by repeated references to it.

Saved observations show three20Gi Bound `gp3-csi` claims and AWS EBS CSI storage classes. This is allocation/interface evidence, not restart/power/storage survival. R3-05 established delivery/offset integrity with no broker fault. Prior collector restart checks concern the evidence sink, not Kafka storage. The real target is VSAN, with ODF planned; sandbox gp3 cannot qualify either. No duplicate destructive infrastructure campaign is proposed.

## Concrete proposed case

| Item | Proposal |
|---|---|
| Boundary | RST-01, one controlled Kafka process/container restart in the existing shared cluster |
| Target candidate | `kaas-kafka/kaas-dev-dual-role-1`, container `kafka`, existing PVC `data-kaas-dev-dual-role-1` |
| Choice rationale | Last saved topology places this broker as follower replica for both event topics; select a non-active-controller follower to minimize disruption. It remains a KRaft voter, so this is still disruptive. Fresh guards must confirm the proposed identity/roles. |
| Fault | One reviewed SIGTERM to the verified supervisor/Kafka process; existing kubelet policy restarts the container in the same Pod. No Pod deletion, rollout annotation, node action, volume detach, SIGKILL or second signal fallback. |
| Data | Two tenants ×16 seed records, followed by one write/read probe per tenant:34 records ×1024 value bytes =34,816 original bytes. |
| Window | At most20 minutes including staging; at most15 minutes from fault to reconciled/stable outcome;60-second final stability. The SRS target stays3 hours. |
| Workers | At most two sequential finite data Jobs, each<=120s, reusing existing image/credentials/PVC and previous100m/256Mi request,1CPU/1Gi limit. No new PVC or quota/limit increase. |
| Clients | Original clients stay suspended. Temporary worker roles are started only by a later approved execution; all new Jobs are held after completion. |
| Custody | Existing seven-day sandbox retention and exported workspace copy. Hash-verify seed ACK journals outside the restarted process before allowing the fault. |

The source pin in selection is the review baseline, not a claim that this new package is already published. Native image digest/ABI is a reuse candidate, not recovery-specific validation. The plan must receive its own reviewed publication pin before execution.

### Ordered stages and barriers

1. **Readiness:** bind current Pod UID/container ID/restart count, node, PVC/PV UID/volume identity and process/supervisor chain. Confirm effective restartPolicy=Always and signal forwarding, exact image/script, Kafka generation/health, all three voters available, non-active-controller target, RF2/fullISR on both event topics, group members0/no lag, independent nonnegative tenant offsets, unchanged quotas/retention/size/cleanup policy, space and evidence access. Require original/prior held clients unchanged, zero unrelated active Jobs, no maintenance/upgrade/rebalance in progress. Refuse the fault if roles or identity differ; do not silently switch target.
2. **Seed:** emit16 unique deterministic1024-byte values per tenant through the existing TLS/SCRAM scoped users, acks=all and no application resend. Seal intent/actual ACK offset/checksum journals. Seed workers close completely. Leave the32 seed records unread; each group stays at its own pre-run baseline, end advances16. Export/hash-verify seed evidence to the workspace before fault admission. Any ambiguous send stops fault admission for reconciliation.
3. **One fault:** after the later specific authorization, signal only the reviewed process/supervisor once, recording request/acceptance/observed exit times and clock uncertainty. No Kubernetes resource deletion is needed or authorized. No application send/consume is in flight. Observe native recovery; never request a second fault to make the expected counter appear.
4. **Recovery:** require exactly one target container restart/new container ID, same Pod UID/node/PVC/PV, unchanged other broker identities/restarts, restored quorum and full ISR. Before new data, require original topic IDs and unchanged group committed offsets, with all16 seed offsets still retained per tenant. Preserve absence/failure evidence instead of resetting offsets or lowering minISR.
5. **Post-recovery data:** only after health, a second finite worker writes one probe per tenant, reads17 expected records per tenant from the existing committed baseline, verifies IDs/checksums/offsets, persists processing receipts before commit and closes groups. Require every one of34 admitted/ACKed IDs to join to a durable receipt/commit; offsets contiguous, final committed=end=baseline+17, members0. Resolve ambiguous outcomes explicitly without automatic resend.
6. **Close:** complete final reconciliation and a60-second healthy stability window, timestamp t1, hold all new Jobs, verify original/prior held client states and no active work, export/hash evidence. No cleanup/deletion or notification is part of the case.

`record-contract.json` freezes the per-tenant expected sets, clocks and admission barriers. `result-template.json` remains DRAFT/OPEN with no event times or invented zero-loss counters.

## What this can and cannot qualify

A later PASS can support only this controlled follower-process/container restart with preserved mounted storage. It demonstrates recovery and survival of the acknowledged unread set and group state under the selected replicated configuration. Peer replicas can supply data during recovery; this does not prove that a particular disk independently retained each copy. It does not test leader failover, abrupt crash/power loss, rolling/full Kafka restarts, infrastructure reboot/volume reattach, VSAN/ODF, sends in flight or business exactly-once effects. Raw-event scope does not restart Keycloak, Registry or their persistence.

RF2/minISR2 can make affected acks=all writes unavailable when one replica is out of ISR. This proposal deliberately quiesces sends, observes health/ISR transition and proves successful writes afterwards; it does not directly measure produce availability during the outage. Both tenant streams have fault exposure; there is no third unaffected tenant in this minimal case. Previously passed live fairness is reused rather than repeated.

Missing DEP-PERSIST-01 evidence blocks an inherited infrastructure/RST-04 survival claim. It need not block a precisely labeled same-Pod process-restart observation that excludes underlying infrastructure failure. RST-02/03/04 and broader RST-01 variants remain open. No-loss/three-hour objectives are preserved, not waived.

## Failure handling and restoration

A signal cannot be rolled back as a Git edit. Restoration is the original container restarting under unchanged controller/Pod/storage configuration. Stop further sends/faults on lost quorum, unexpected extra restart, Pod/node/PV identity change, missing record/offset, ambiguous accounting, evidence failure, pressure/expiry risk or missed observation bound. Preserve evidence and request the owner's intervention if normal restoration fails. Do not delete/recreate resources, scale brokers, reduce ISR, enable unclean election, truncate retention, reset offsets or force a second restart.

The900-second observation limit is a budget stop, not a replacement for the10,800-second requirement: exhaustion means INCOMPLETE within this package, not proof that the3h target was missed. Whole t0→t1 includes reconnect/post writes, drain, reconciliation and stability, not just Pod Ready. The evidence observer must remain available through the entire bound. No fault proceeds without the accepted20-minute window being available; no automatic extension.

At a proposed maximum seed age300s and safety600s, time-only margin is21600−300−900−600=19,800s; using the full3h target gives9900s. These are DERIVED screens under selected6h retention. Effective retention.bytes/compaction, actual age, space and policy changes can reduce usable history; arithmetic is not a persistence guarantee.

## Inputs and internal work

Only user inputs still needed:

1. **Inherited evidence reference:** existing supplying project/service, requirement/version, accountable owner and evidence link/path covering storage survival, plus covered failures/applicability to target volumes. A document/reference is sufficient; no new storage experiment is requested. If unavailable now, keep the broader claim OPEN while preparing this limited process case.
2. **Later exact fault/window approval:** once concrete process/identity binding is reviewed, approve one controlled restart with the20-minute staging/15-minute recovery bound and60-second stability. Current preparation authority authorizes no disruption. No general deletion permission is sought.

Already settled: sandbox owner/approver and primary responder is the user, no backup contact, seven-day evidence plus workspace export, held original clients, no external notifications, no new quota/resource budget. Do not ask for these again.

Internal work before an execution-ready package: integrate/review two bounded native phases with seed/export/fault/recovery barriers, prepare exact guarded process action from read-only installed-process inspection, and add/run recovery-specific offline checks only when later requested. There is no recovery-specific runnable driver or validated Job in this preparation. These are implementation tasks, not missing decisions to push back to the owner. No build or test was run for this request.

## Primary behavior references

The inspected [Strimzi0.51 startup script](https://raw.githubusercontent.com/strimzi/strimzi-kafka-operator/0.51.0/docker-images/kafka-based/kafka/scripts/kafka_run.sh) ends by executing Tini with the Kafka start script. [Tini0.19 documentation](https://raw.githubusercontent.com/krallin/tini/v0.19.0/README.md) explains child signal forwarding and exit-code remapping. The installed Tini version/process chain is not yet inspected; source-family behavior is not a verified live fault method.

[Kubernetes1.34 Pod lifecycle](https://v1-34.docs.kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/) describes container restarts under Always within the same Pod/node. A Pod recreation or node move is a different boundary and fails this variant's identity guard. References checked December2,2026; no runtime behavior is inferred from documentation alone.
