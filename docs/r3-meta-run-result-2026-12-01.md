# R3-02 metadata authorization result — December 1, 2026

**PASS_SCOPED_META.** Sandbox access was restored with verified TLS and the `admin` identity. The single authorized metadata-only probe from `f34b9b50e88864db07a220a47c463e1adb51fde7` completed normally in **39.198 seconds** (external watcher: 46.09 seconds), with one start and no automatic retry.

| Phase | Observed result |
|---|---|
| Own-topic positive control before | OWN_METADATA_OK |
| Explicit foreign-topic negative check | FOREIGN_DESCRIBE_DENIED |
| Own-topic positive control after | OWN_METADATA_OK |

The current Ready `kaas-sbx-b-events` topic was verified before execution; denial was correlated with that exact resource rather than an absent topic. The A producer credential, scoped ACL specification and delivered credential binding were checked against the R1 contract. Credential equality was compared in memory; no passwords or password hashes were exported.

## Readiness and execution

Three brokers were Ready. Kafka was Ready before and after; its generation and configuration were unchanged. The operator public CA matched the listener trust, and a fresh Ready EndpointSlice/Pod/Service binding fixed all phases to `kaas-dev-dual-role-0`, `10.131.0.19:9093`. The binding was checked again after execution. Hostname verification and TLS/SCRAM remained enabled.

The runtime source lock was `7d21eb96309deb386896f63d7a833d4f023676d614af38c23c64d1e252058e86`. The observed runner image was:

```
image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a
```

Job `kaas-r3-meta-v1-r1`, Pod `kaas-r3-meta-v1-r1-8dwls`, ran under `restricted-v2`, exited 0 without restarts and reached Succeeded. Its stdout result matched its termination-message result and authorized profile/source pins. The reviewed supervisor writes an ephemeral result file, but that file was not independently read after exit.

The result accounts for **three metadata requests and nine SASL exchanges: twelve RPC start attempts**, with **zero topic value bytes**. These are client/source accounting results, not packet-capture measurements. No producer/consumer test or other security case ran.

## Preserved controls and closeout

The original four R2 client Jobs and four earlier probe Jobs retained their exact UIDs and resourceVersions, `suspend: true`, and zero active Pods. The new META Job reached terminal completion and was then suspended; all nine Jobs were checked again at session close. Only the new probe's scoped ServiceAccount, immutable configuration, network policy and Job were registered. No ArgoCD sync or change to existing Kafka/tenant configuration occurred.

Registry deletion was neither changed nor exercised: this operation performed zero Registry API operations and reuses the earlier disabled-policy findings. External notifications remained disabled. No further case is armed; the published source defaults remain disabled. The memory-only credential session has closed.

## Evidence and limits

The capsule is [meta-run-2026-12-01](../qualification/r3/r3-02/meta-run-2026-12-01/), with its hash manifest, readiness, source/profile, public resource observations, raw stdout/termination results, operation argument journal and final Job snapshots. Exact executed observer scripts are archived there. Only the December 1 observer authority/time window/output envelope changed; the f34b9b5 client source was unchanged. The raw termination JSON's harmless trailing blank line is preserved.

Evidence must be retained through at least **2026-12-08T07:52:51Z**. No automatic TTL or cleanup was configured. A byte-identical second copy is in the coordinator workspace at `docs/reviews/r3-meta-v1-r1-2026-12-01/`, with a separate validation receipt. A portable copy of the pre-publication artifact validation is [artifact-validation-2026-12-01.json](../qualification/r3/r3-02/meta-artifact-validation-2026-12-01.json). Seven-day retention is a custody obligation, not proof of future storage survival.

This closes explicit foreign-topic Describe denial for this principal/resource pair with successful surrounding own-topic controls. It does not prove blanket metadata confidentiality, topic-list filtering, administrative denial, hostile Kubernetes tenant isolation, capacity, recovery or no-loss behavior. **Eight runtime items remain in the security/payload/quota area:** HTTP wrong CA, HTTP wrong hostname, ADMIN, Kafka network boundary, HTTP network boundary, SECRET, payload limits and quotas. Broader recovery, continuity and release acceptance remain separate.

These December 1 results and documentation are included in the owning META result publication commit. The publication does not repeat the probe or change cluster resources. The November 30 outage and incomplete checkpoint remain historical records.
