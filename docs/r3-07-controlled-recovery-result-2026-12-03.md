# R3-07 controlled follower recovery result — December 3, 2026

**PASS for the selected controlled follower-process restart. All 34 acknowledged messages reconciled; no missing or corrupt records and zero final lag.** This is not full R3-07 or inherited storage-survival qualification.

Owner authority: “Proceed with R3-07 from 227cac2: refresh readiness and the window, perform the single approved restart, reconcile messages and document results.” Published package:227cac2632bc53b62320420b8771d1360c479289; implementation source2c267cc and lock `d9004850b457d88547f0730f9e0f9bfdc65b3d0be2b43e9ec2c54c1c4831e89f` verified unchanged. No code correction, image rebuild, retry or second run was needed.

## What actually ran

Fresh verified-TLS memory-only authentication, source/health/identity/storage/Job checks passed. The old local CLI credential was Unauthorized; the previously supplied owner credential worked without being written to disk. Fresh authority window: **December3,11:43:20–12:03:20 Asia/Jerusalem (09:43:20–10:03:20 UTC)**. The historical approval receipt is consumed; it does not authorize a later run.

Four finite sequential Jobs ran: before-offset metadata,32 seed records, recovery with2 post-recovery records, final-offset metadata. Metadata checks established leader0/fullISR{0,1}, no active group members and independent committed=end baselines. The seed journals were exported, fsynced and semantically audited before fault admission. The driver then refreshed configuration/identity/health, bound the current immediate Kafka-Java child of Tini and issued **one guarded SIGTERM** to `kaas-kafka/kaas-dev-dual-role-1`. The signal receipt was ACCEPTED.

Pod UID `a37dd96a-ff4d-48a0-892c-809bdd145120` remained unchanged. Target restart count increased exactly **5→6**; its container ID changed. Node, Pod, PVC/PV identities and volume specification were preserved; other broker identities/restart counts and service configuration were preserved. No Pod delete, rolling restart, scaling, quota change, PVC creation or forced repair occurred.

## Reconciliation and recovery

| Tenant | Baseline committed=end | Seed ACK offsets | Probe offset | Final committed=end | Received/committed |
|---|---:|---|---:|---:|---:|
| A |6012|6012–6027|6028|6029|17/17|
| B |1981|1981–1996|1997|1998|17/17|

32 unread seeds survived the restart; both post-recovery probes were acknowledged. Exported seed/recovery journals passed seal/hash-chain, exact identity/set, checksum, offset and receipt-before-commit checks. Final metadata confirmed no group members, no lag and retained seed ranges. Total: **34 records /34,816 original value bytes**, no missing or corrupt messages. The data budget was unchanged.

Fault-intent to reconciled-and-stable completion: **155.323 seconds**, including **68.822 seconds** of polled final stability. This is the combined recovery/reconciliation/stability duration, not a claimed155-second broker outage. It passed the900-second observation budget and10,800-second SRS target for this selected case; the whole run stayed inside the refreshed1200-second window.

## Closeout and evidence

All **51 pre-existing Jobs** retained their UID/resourceVersion/suspension/active state. The four original R2 client Jobs remain suspended; all **four new terminal Jobs** were suspended after completion. Final active Jobs:0; all three brokers healthy. Credentials stayed memory-only and the session closed. No next run is armed. Source profiles/approval templates remain disabled, R3-08 stays suspended, deletion and external notifications remain disabled.

- [Driver result and raw execution](../qualification/r3/r3-07/run-r307-20261203a/result.json), with events, executed source/manifests, lifecycle receipts and four exported journals.
- [Fresh readiness and closeout](../qualification/r3/r3-07/execution-227cac2-2026-12-03/execution-closeout.json).
- [Explicit offset reconciliation](../qualification/r3/r3-07/execution-227cac2-2026-12-03/offset-reconciliation.json).
- [Local re-audit of both exported phases](../qualification/r3/r3-07/execution-227cac2-2026-12-03/closeout-phase-reconciliation.json).

Both directories have SHA-256 manifests and a second copy in the shared workspace. This is a C0 source/evidence assessment, not a new independent C3 concurrence. No unrelated regression suite or additional live test was run.

## Remaining acceptance limits

This case covers a quiescent controlled follower-process/container restart with preserved storage. It does not establish leader failover, abrupt/full/rolling/infrastructure restarts, concurrent sends during failure, storage media survival, VSAN/ODF behavior or production capacity. DEP-PERSIST-01 supplying owner/project/version/failure-scope/applicability evidence remains open for broader inherited durability claims; sandbox gp3 observations cannot substitute for it. No extra destructive test is implicitly authorized.

The selected sandbox recovery case is complete. R3-08 continuity is owner-suspended for the real environment. The smallest next step is **R3-09: consolidate the service blueprint, this scoped result and explicit deferred/inherited limitations for owner handover acceptance**. Full production qualification remains separate. No new test is automatically required or scheduled by this result.
