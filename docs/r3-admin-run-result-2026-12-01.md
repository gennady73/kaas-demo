# R3-02 bounded ADMIN authorization — December 1, 2026

**PASS_SCOPED_ADMIN.** The single authorized metadata/read-only administration check ran once with no automatic retry. Client duration: **38989 ms**; external watcher: 45.908 seconds. No Kafka topic values were sent.

| Phase | Observed outcome | RPC start attempts |
|---|---|---|
| positive_before | DESCRIBE_CONFIGS_OK | 4 |
| negative | DESCRIBE_CONFIGS_DENIED | 5 |
| positive_after | DESCRIBE_CONFIGS_OK | 4 |

## Scope and readiness

Verified-TLS API access authenticated as admin. All three Kafka brokers were Ready and Kafka was current-generation Ready. Tenant A producer authentication/ACL/quota specification matched the pinned R1 source, its credential delivery matched in memory, and listener/public-CA binding was checked. The existing nine Jobs, including all four R2 client Jobs, were suspended and active0 before the operation.

Runtime client source was exactly `f34b9b50e88864db07a220a47c463e1adb51fde7`, with unchanged17-file package fingerprints and the existing runner image:

```
image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a
```

A fresh Ready backend was pinned by numeric IP, Pod UID and bootstrap Service UID; TLS hostname verification and SCRAM remained enabled. The binding was revalidated before/after execution. Runtime source-lock hash was `7d21eb96309deb386896f63d7a833d4f023676d614af38c23c64d1e252058e86`.

## Observer provisioning

The prepared registration was byte-checked against `58e30338cabd85ce9556ae6a2a11f5e3d631638c`. It created AppProject `kaas-r3-security-observer` and Application `kaas-r3-config-observer`; source was pinned to `a113d28508e967dfdf7d5cb15125f2fde370aeb3`, directory `candidates/r3-admin-observer`, include **user.yaml only**. Existing controller KafkaUser permissions were verified; no RBAC grant was added. Comparison showed exactly one missing KafkaUser before one manually requested sync, with prune/force false and retry0. Automatic sync remains absent.

The new `kaas-r3-config-observer` has SCRAM-SHA-512 and **literal tenant A events topic Describe + DescribeConfigs only**. No Read, Write, group, cluster or wildcard ACL was granted; existing tenant ACLs were not changed. Operator Ready/current generation, exact spec and generated Secret owner UID were verified. Create-only delivery placed an immutable Secret in kaas-demo using memory/stdin; credential contents and password hashes were not exported. Final credential equality was checked in memory again.

This observer has topic-wide DescribeConfigs permission; the bounded client requests only `retention.ms`. The successful controls verify a real configuration response without exporting its value. The tenant negative phase first verifies own-topic metadata access, then expects the typed DescribeConfigs authorization denial. This limits claims to read-only configuration authorization for this topic/principal pair; it does not prove mutating Admin API denial, all administrative privileges or blanket tenant isolation.

## Execution and containment

Job `kaas-r3-admin-v1-r1` used the reviewed90second client/20second phase/120second Job bounds, three cold phases, one Pod and no retry. It requests100m CPU/256Mi and limits500m/512Mi, no PVC, service-account token disabled. Observed Pod: `kaas-r3-admin-v1-r1-wr2hx`; SCC: `restricted-v2`.

For a scoped pass, source accounting is **three DescribeConfigs requests, one metadata request and nine SASL exchanges = thirteen RPC start attempts**, zero topic values. These are client/source observations, not packet capture. Result stdout and Kubernetes termination message agree. The supervisor's ephemeral result file was not independently read after exit.

The completed probe Job was suspended. Final receipts verify all **ten** Jobs suspended/active0, with original nine UIDs/resourceVersions unchanged. Kafka remained Ready with unchanged generation and tenant spec. The observer Application remains manual/Synced at its pin; the observer account, scoped infrastructure and immutable delivered Secret remain for owner-controlled disposition. No deletion/pruning/revocation or automatic cleanup was performed or enabled. Registry deletion was neither changed nor exercised; zero Registry API operations. External notifications remain disabled. No further case is armed.

## Evidence and disposition

[Sealed capsule](../qualification/r3/r3-02/admin-run-2026-12-01/) contains operation arguments (no stdin/private responses), readiness, pinned one-object comparison/sync, sanitized credential binding metadata, actual phase/result/image/profile evidence and final Job preservation checks. Exact executed observer scripts are archived separately from unchanged runtime sources. A byte-identical copy is in shared workspace `docs/reviews/r3-admin-v1-r1-2026-12-01/`; artifact validation receipt is `docs/reviews/r3-admin-validation-2026-12-01.json`. A [portable pre-publication validation receipt](../qualification/r3/r3-02/admin-artifact-validation-2026-12-01.json) is included in this repository.

Retain through at least **2026-12-08T08:08:23.737522+00:00**. Seven-day retention is a custody obligation, not proof of future infrastructure survival. Source arming defaults remain disabled; the historical execution envelope records this one authorized attempt only. No prior live case or behavioral suite was rerun. Results, sanitized evidence and documentation are included in the owning ADMIN publication commit. Publication does not rerun the probe or change cluster resources.

ADMIN is closed for this scoped read-only authorization case. **Seven runtime area items remain:** HCA, HHOST, NET-K, NET-H, SECRET, payload limits and quotas. Recovery, continuity/capacity and final release acceptance remain separate.
