# Bounded Kafka CA and hostname candidates

**Prepared offline; deployment/execution disabled. New source has not been compiled or tested.** Only existing R3-02-KCA and R3-02-KHOST are covered. This package introduces no new qualification campaign and does not close either gap.

## Two proposed checks

| Case | Valid-before / valid-after | One negative | Acceptance guard |
|---|---|---|---|
| KCA | Existing Kafka CA, real bootstrap hostname, HTTPS endpoint identification | Current, parseable unrelated CA; same real endpoint/name | Typed PKIX path-build/no-trust-anchor rejection before any SCRAM; same leaf in all phases. Malformed/expired PEM, generic TLS errors and timeout cannot pass. |
| KHOST | Existing Kafka CA and correct hostname | TCP still dials the real hostname; TLS verification uses `kaas-r3-hostname-mismatch.invalid` | Chain must validate, leaf must match controls, correct DNS SAN must be present, wrong name absent, and socket-aware HTTPS endpoint verification must reject. DNS failure, SNI rejection and missing/wildcard SAN are inconclusive. |

Every phase uses a fresh JSSE connection. SNI is explicitly empty in **all** phases so the correct SNI name cannot override the mismatched verification name. This is a new candidate transport setting, not something already tested by AUTH. Correct-name controls must succeed without SNI; otherwise stop. No custom trust-all manager, hostname-verification bypass, broker/DNS/certificate mutation or fallback is present.

The extended trust-manager wrapper first delegates certificate-chain validation, then still delegates the real socket-aware HTTPS check. Its proposed hostname observation is deliberately named `ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN`. That enum alone is not proof of an exact hostname cause: socket-aware algorithm constraints must be distinguished during the still-unperformed source/behavioral validation. `source-review.json` lists this explicit open item. Raw exception messages are not used as proof or exported.

**Positive-control scope:** fresh controls are TLS-only. Historical AUTH evidence supplies the previous selected listener's successful TLS/SCRAM/own-metadata path, not a fresh metadata result for these future attempts. This narrower control contract differs from the old C6 proposal's “TLS and metadata” wording and remains proposed for review. No additional Kafka metadata call is silently authorized.

## Bounds and resource reuse

Per case: valid / negative / valid; maximum3TLS connections, one negative,20seconds per phase,90seconds client,120seconds Job, no retry. These are client-level budgets, not measured wire packet/handshake-byte counts. No Kafka protocol requests, producer/consumer operations, payloads or credential mounts. Both cases together propose at most6connections/2Pods, sequentially; KHOST only after KCA outcome review. No automatic chaining is supplied.

Reuse the AUTH-pinned image digest `41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a`, proposed Java21.0.12/Python3.9. The new TLS source uses JSSE only and has no Kafka SDK classpath dependency. AUTH's successful compilation/runtime does not validate this changed source. No image was built or pulled.

Per Pod requests100mCPU/256Mi, limits500mCPU/512Mi, memory tmp64Mi/evidence1Mi. New resources per case: tokenless ServiceAccount, immutable source/public-fixture/profile ConfigMap, matching NetworkPolicy and suspended Job. Existing public Kafka CA ConfigMap `kaas-demo/kaas-r2-cluster-ca` is read only. No new PVC/operator, broker rollout, principal or Secret delivery. No other service configuration is changed.

`disabled/` contains both disabled profiles/manifests. Approval hash, new source commit, authorization and time window are unset; all execution/deployment flags false; Job suspend=true/backoffLimit0/restartNever. There is no active Kustomize/GitOps reference. Preserve all four original client Jobs **and** the completed AUTH probe Job suspended. Deletion and external notifications remain disabled. No bootstrap, sync, registration or workload was performed.

`fixtures/wrong-ca.crt` is a generated public self-signed CA valid2025–2036, with provenance/fingerprint. Its private key was generated in memory and never serialized. Runtime candidate checks current validity, CA status, self-signature and inequality with every mounted real-CA DER. No existing CA bundle is changed. No future expiry/rotation claim follows.

## Source, evidence and remaining work

`source/` contains the new uncompiled Java candidate, supervisor adapted from AUTH's process/deadline/evidence handling, and source-lock. The supervisor binds fixed endpoint, separate case/profile, source hashes, image pin, finite window and approval hash; compares all three leaf fingerprints; rejects ambiguous/late results; suppresses raw JVM/provider stderr. Source inspection is not containment proof: the modified code and copy-on-generation manifests have not been executed.

`reused-evidence.json` fingerprints the sealed AUTH source/results and original C6 matrix. `source-review.json` records open compilation/classifier/control-scope issues. `artifact-manifest.json` fingerprints this prepared package; it is a preparation inventory, not runtime evidence.

Before live use, complete the listed source/compilation/behavioral validation under separate permission to run those checks, then publish/pin the new source. Obtain explicit one-attempt/window authority for each selected case; refresh only applicable health, CA, image, peer/labels, name-collision, quota/permissions and protected-Job observations. Create a new immutable armed ConfigMap; never overwrite the disabled preparation or existing CA. Do not interpret source presence as execution authority.

Stop for missing/failed positive controls, changed leaf/CA/image/profile, unexpected negative success, wrong-layer/local/TLS/SNI/transport errors, deadline/output/evidence limits or changed protected Jobs. Suspend only the new case Job and confirm termination; preserve evidence without retry or security-policy changes. A future normal exit must agree with actual Pod image/source/profile and exported stdout/termination. As with AUTH, memory result-file writes are source-supported, not independently durable infrastructure evidence. Retain future records7days in sandbox plus a verified shared-workspace copy; no TTL/cleanup automation.

No cluster or external network access, Java/Python candidate invocation, compilation, test, deployment, notification or Kafka traffic occurred during preparation. Only local document/source inspection, public-fixture generation and disabled manifest assembly were performed.
