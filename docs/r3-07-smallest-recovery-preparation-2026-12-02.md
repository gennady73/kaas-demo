# R3-07 inherited evidence review and smallest recovery proposal

**Prepared locally; disabled, not execution-ready. No tests or cluster actions ran.** The [recovery package](../packaging/r3-recovery/README.md) proposes one controlled Kafka container/process restart, preserving its Pod and PVC, using34 synthetic records/34,816 original value bytes across the existing two tenants. It defines a20-minute overall window,15-minute recovery observation stop and60-second stability, retaining the three-hour SRS objective.

## Evidence disposition

| Evidence | Finding | Claim boundary |
|---|---|---|
| Working SRS4.5/DEP-PERSIST-01; C1/C3/C4/C7 handoffs and C7 recovery templates | Storage survival is declared inherited; source project/version, accountable owner, report and volume/failure applicability are not supplied in inspected records | OPEN inherited interface, not inspected infrastructure qualification |
| Saved Nov25 StorageClass/Nov27 PVC snapshots and Dec2 broker mounts | Three20Gi Bound gp3-csi claims, EBS CSI, delete reclaim policy; broker1 uses its existing data PVC | VERIFIED saved configuration, not fresh health or restart/power survival |
| Successful R3-05 delivery/offset and reload evidence | Existing ABI/image, scoped users, durable journals, offsets and health were exercised with no broker restart | Reusable integration evidence; not RST recovery |
| Source-family startup and Kubernetes container lifecycle documentation | Controlled signal through a verified supervisor and Always restart policy is a possible same-Pod method | PROPOSED until installed process/version/permissions are inspected; no restart command armed |

No supplying infrastructure report was located in the listed artifacts; this is not a claim that the supplying project has no evidence elsewhere. The inherited guarantee remains required for the broader infrastructure claim. Sandbox gp3 does not qualify the VSAN target or planned ODF. Missing references do not create a duplicate durability campaign or prevent offline implementation of a limited process case.

## Smallest useful scenario

Candidate `kaas-dev-dual-role-1` is a follower of both event partitions in the last saved topology. Require a fresh non-active-controller/follower check before binding the action; it is still a quorum voter. First ACK16 records per tenant with acks=all, leave them unread, seal/export seed evidence, then quiesce all harness clients. One later-approved controlled signal restarts only that container. Require same Pod/node/PVC/PV and exactly one target restart. Recover full health/ISR, verify groups remain at their independent baseline offsets, write one probe per tenant and consume/checksum/commit all17 records per tenant. Include reconciliation and60s stability in recovery time; hold all temporary Jobs afterwards.

This minimizes ambiguous sends and changes to deployed state. It qualifies neither leader reconnect/failover nor abrupt/rolling/full/infrastructure restarts. Replication can repair a restarted copy, so it cannot by itself prove underlying media durability. The no-loss requirement remains; scope is explicitly limited. All original client Jobs stay held, and no delete/restart fallback, configuration/quota change or notification is authorized.

## What is needed

From the owner: **(1)** a reference to the existing inherited persistence requirement/evidence and accountable owner, with scope/applicability; **(2)** later approval of the concrete one-container controlled operation/window after process binding is ready. Missing infrastructure evidence remains an open broader-claim input, not a demand to delay all scoped process preparation. No further resource, support, backup or custody choice is needed now.

Internal next work: integrate bounded seed/post native phases and fault barriers, bind exact live process/UID/PV guards through read-only inspection, and prepare recovery-specific offline validation under a later instruction. The package deliberately contains no runnable driver/Job or executable fault command yet. Its configured candidate image reuses the verified R3-05 image; recovery-specific runtime behavior is not tested.

Source/field review, byte arithmetic, JSON parsing and disabled-gate checks are static preparation checks, not tests. The evidence index contains inspected source hashes; validation receipt is `packaging/r3-recovery/evidence/static-review.json`. No credentials were accessed; no Jobs were queried or modified; no build, deployment, test, commit or push occurred. R3-07 remains NOT_RUN, and R3-08/09 remain separate.
