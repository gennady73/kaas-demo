# R3-02-AUTH: single bounded metadata-only probe

**PASS for the selected AUTH case**, 2026-11-30. One attempt, one Pod, no retries. Valid credentials succeeded, the wrong password received the expected broker rejection, and valid credentials succeeded again. No Kafka topic data was sent.

| Phase | Observed outcome |
|---|---|
| Valid before | OWN_METADATA_OK |
| Wrong password | BROKER_SASL_REJECTED |
| Valid after | OWN_METADATA_OK |

Client runtime **37.270 seconds**, normal exit0; externally observed terminal state after46.74seconds from starting the Job. These are different clocks: client time excludes scheduling/startup, while the Job had a120second deadline. Three per-phase20second limits and total90second client limit were retained. Supervisor logs report zero raw SDK stderr bytes for all three phases. No producer/consumer API operations, application value bytes or automatic topic creation were used.

## Source and readiness

Published package `8c2eced3d359639915affdc7805d4ebdb16104f6`; exact probe source `96b046d44a671b2d2aaaa77cdc0aa035e9a4b644`. Existing image pin and observed Pod imageID both end in `sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a`. Runtime verifies the SDK4.2.1.redhat-00003 jar SHA and exact source-lock. Observed profile SHA `653b35c5f1bbd0d17eaaaa25cb8645f13613774bf0c6377cc4c5547c2fceeb9a`; source-lock SHA `e556bee685013f2db0fdf09bd5fb86e9bc878e84e41a10fb266e1f08092fe0ca`.

Refreshed the published33GET discovery before registration. Kafka/topic/principal Ready with current observed generations; three Ready broker peers and three ready bootstrap endpoints, credential/CA delivery matches, pinned image present, tenant/Kafka Applications Healthy/Synced with automatic sync absent. Scoped resource-name collision and permission checks passed; four existing Jobs were freshly suspended/active0. These GET health checks do not independently establish a full backend ISR/quorum-lag query. A local gate initially used `match` rather than `client_ca_matches_backend` for the CA receipt: corrected against the already-exported data without repeating discovery or starting a probe. Diagnostic retained; no live attempt was consumed before readiness passed.

User explicitly authorized the one bounded execution. A fresh600second authority window and new immutable armed ConfigMap were derived from the published disabled package. Its original disabled files remain unchanged. Created only the scoped ServiceAccount, armed source/profile ConfigMap, NetworkPolicy and suspended Job, then started that Job once. Actual SCC was `restricted-v2`, UID1000770000, token automount disabled, read-only secret/CA mounts and pinned image. The successful valid phases provide actual selected in-Pod DNS/TLS/SCRAM/metadata-path evidence; they do not prove forbidden-peer isolation.

## Closeout and evidence

Job `kaas-r3-auth-96b046d-r1`; Pod `kaas-r3-auth-96b046d-r1-gjphg`. Pod Succeeded, exit0/Completed, no container restart. Controller JobComplete observed; the new completed Job was then suspended and active=0. Exactly one probe Pod was observed and retained. The four original client Jobs have identical before/after/close UID/resourceVersion projections, suspend=true and active=0. Kafka remained Ready at unchanged generation. No broker/topic/ACL/credential/Registry configuration or external notification changes were made.

Registry deletion remains the owner's disabled policy. This AUTH run made no Registry API calls; the earlier same-day effective false flags remain the applicable Registry evidence. The Registry CR was read at closeout, not modified. No fresh dynamic-property verification is claimed.

[Evidence directory](../qualification/r3/r3-02/auth-run-2026-11-30/): source/profile registration receipts,33GET readiness exports, start/watch/stop records, actual terminal Pod/Job, stdout, termination JSON, conclusion, custody and executed orchestration-source snapshots. Stdout JSON and termination JSON match exactly, with normal exit/source/profile/SDK/image binding. `probe-result.json` is parsed from stdout. The memory-backed `/evidence/result.json` was written and fsynced before those outputs by the reviewed supervisor, but was **not independently read after container exit**; no third independent file observation is claimed. The result/status and source binding are the basis of this scoped acceptance, not proof of long-term evidence-disk or infrastructure durability.

Sanitized evidence exported here and hash-verified into shared workspace `docs/reviews/r3-auth-96b046d-r1-2026-11-30/`. Keep sandbox Job/Pod/records at least through **2026-12-07T10:12:51Z** and preserve the second copy; no automatic TTL/cleanup. Credentials and runtime login token stayed in process memory/mounted existing Secret; no passwords, token values or password hashes were exported. Session closed. No commit/push occurred for this execution task.

**Closes R3-02-AUTH only.** Remaining nine C6 security gaps, payload/quota, broader Registry resilience/audience/serde, recovery/no-loss, final continuity/capacity and release acceptance are unchanged. No whole-R3, production, revocation, forced-exit or network-denial PASS is implied. No further execution follows this result.
