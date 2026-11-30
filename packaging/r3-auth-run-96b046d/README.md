# Bounded AUTH run preparation at96b046d

**READ-ONLY CONFIGURATION REFRESH COMPLETE; DEPLOYMENT AND EXECUTION DISABLED.** This package snapshots source commit `96b046d44a671b2d2aaaa77cdc0aa035e9a4b644` exactly. No new source edits, compilation, offline test rerun, cluster write, pod exec, probe or producer/consumer operation occurred in this preparation. The four R2 client Jobs were freshly observed suspended/active0 and left unchanged.

## Fresh observations

At2026-11-27T12:09:21Z (14:09Asia/Jerusalem),33bounded HTTPS GETs completed asadmin in18.127s. API CA verification remained enabled; bearer existed only in process memory and was cleared on exit. No credential values or password hashes were persisted. The earlier interrupted session stopped at its password prompt before sending any request. [Request receipt](readiness/refresh-result.json) preserves exact endpoints/methods/timestamps, with the executed discovery source archived as text.

- Kafka kaas-dev Ready at observed generation2;3broker Pods Ready, zero restarts. This resource/status observation does not prove a fresh backend full-ISR/quorum-lag query.
- Own topic kaas-sbx-a-events and SCRAM principal kaas-sbx-a-producer Ready; the scoped Describe ACL is present. Topic1partition/RF2/minISR2/6h retained.
- Bootstrap9093 has3ready endpoints. Existing Kafka ingress admits thekaas-demo namespace. The proposed unique-label AUTH policy permits only matching CoreDNS and broker9093, with no ingress, sink or collector access. Policy manifests/Pod labels match by inspection; no in-Pod network test occurred.
- Delivered password is nonempty, UTF8/no newline or NUL and byte-equal to the backend secret. Evidence records booleans and metadata only, never password values, lengths or hashes. Delivered public CA matches the backend CA and has validity2026-11-23 through2027-11-23; public certificate metadata is retained. Actual future nonroot mounts/TLS/SCRAM remain runtime checks.
- Runner digest41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a exists in the current ImageStreamImage. Static exact-base inventory shows Java21.0.12/JDK compiler, Python3.9 and timeout. SDK4.2.1.redhat-00003 jar/hash is unchanged from the sealed offline evidence. Neither image pull nor target source-launcher execution was tested here.
- Namespace UID/group range1000770000/10000, prior restricted-v2 admissions and namespace image-puller binding were inspected. The new Pod proposes fsGroup1000770000 within that range, no fixed root UID, no token/RBAC. New-ServiceAccount admission/pull-secret attachment and actual mount permissions are not proved by those observations.
- Kafka and tenant GitOps Applications Synced/Healthy with automatic sync absent; existing pinned source revisions unchanged. No namespace ResourceQuota or LimitRange objects observed; scheduling headroom is not asserted.
- The main base Alertmanager configuration has no SMTP relay or external-delivery integrations. No rule or route was changed and this probe has no notification destination/code. This does not claim a new exhaustive audit of every generated/aggregated monitoring configuration.

See [readiness summary](readiness-summary.json) for VERIFIED observations, DERIVED policy/admission interpretations and unproven runtime checks. Historical failed/succeeded Pods are retained as existing records, not treated as newly active work or cleaned up.

## Concrete disabled package

[resources.yaml.disabled](resources.yaml.disabled) contains exactly4inactive objects: tokenless ServiceAccount, immutable source/profile ConfigMap, unique-label NetworkPolicy, suspended Job `kaas-r3-auth-96b046d-r1`. No active Kustomize/GitOps root references this path. No registration/sync/prune or cluster deployment occurred. The only source files mounted are the exact committed Java/Python/logging/source-lock snapshot; no test harness is in the runtime ConfigMap.

[profile.disabled.json](profile.disabled.json) fixes the published source, SDK/image/protocol contract and run ID, with execution/deploymentfalse and external notificationsfalse. Authority and start/end window remain unset; approved-profile SHA environment is empty. The separate [run record](run-record.disabled.json) records the current disabled-profile hash, owner/custody, acceptance and stop rules. It does not grant run authority.

One new Pod at most; request100mCPU/256Mi, limit500mCPU/512Mi. Memory-only tmp64Mi/evidence1Mi, no new PVC/operator/build and no broker rollout. Three cold phases valid-before/wrong-password/valid-after. Client max90s, phase20s, Job120s; at most4Kafka RPCs/phase and12overall, no retry/fallback, one own-topic metadata request/phase, zero application payload bytes. One negative phase only. These are enforceable source/config bounds, not measured target resource usage or wire-packet counts.

## Activation, stopping and evidence — future instructions only

1. Publish this package and review its fingerprints. Before authorized deployment, stop on any name collision or changed namespace/credential/CA/image/health/Job state. Reuse current evidence while fresh; do not repeat unrelated R2/soak/security campaigns.
2. Obtain explicit authority for deployment and the one bounded AUTH attempt, with a concrete start/end window (proposed at most600s). Freeze a new uniquely named immutable armed ConfigMap and profile SHA; never modify an already created immutable ConfigMap. This preparation intentionally provides no automatic arming tool. Do not mistake the disabled-profile hash for an execution approval.
3. Only after that authority, register the separate SA/CM/NP and suspended new Job. Check actual SCC, image pull and mounts without changing Kafka/ACL/credentials. Any required check that itself starts the client belongs inside the separately approved bounded attempt; no hidden readiness probe is authorized here.
4. Start only the newly named AUTH Job when gates pass, and observe90sclient/120sJob bounds. Keep all four old client Jobs suspended; do not alter their manifests, schedules or results. No automatic retry or broad rollout.
5. On a stop condition, suspend only the new Job and verify termination. Stop takes priority over preserving in-memory evidence; capture sanitized status/stdout/termination/result/export when available. Missing/conflicting/lost evidence makes the attempt nonpassing, never a reason to repeat automatically. Do not relax TLS or change credentials/ACL/policy to force acceptance.
6. Accept only the three expected outcomes, normal timely exit0, matching result/stdout/termination, actual image/source/profile/SDK binding and an exported/hash-checked copy. Retain completed Job/Pod plus shared-workspace export for the previously accepted7days, no automatic TTL/cleanup. Then record AUTH only; full-service acceptance remains separate.

Gravitino is cancelled by the user2026-11-27 and is not a prerequisite. Keycloak identity/access remains withC6; C5schema-registry work retains its existing contracts. No Keycloak/schema/catalog activation is included in this metadata-only AUTH increment.
