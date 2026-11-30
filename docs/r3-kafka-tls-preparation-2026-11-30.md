# Wrong-CA and hostname checks prepared offline

**Follow-up:** [Offline compilation/source review](r3-kafka-tls-compile-review-2026-11-30.md) passed compilation and corrected the classifier. The original preparation description below is historical; no behavioral/live tests have run.

**Two disabled candidates prepared; no compilation or tests run.** See [package and explicit open source-review items](../packaging/r3-kafka-tls-probe/README.md).

- **R3-02-KCA:** valid Kafka CA / valid unrelated CA / valid Kafka CA. Require typed chain-path rejection with the same peer leaf and successful controls.
- **R3-02-KHOST:** correct name / deliberately mismatched verification name / correct name. TCP always dials the real endpoint with correct CA; preserve HTTPS verification. Require valid chain, same leaf, controlled nonmatching SAN and endpoint-check rejection. DNS/transport/SNI/generic TLS errors cannot pass.

Proposed per-case bounds: three TLS connections, one negative,90second client,120second Job, no retries; at most one new Pod at a time. No Kafka protocol requests, metadata requests, credentials, producer/consumer calls or topic payloads. Use the AUTH-pinned image; no build/pull/new PVC/operator/broker rollout. The public wrong-CA fixture was generated locally without serializing its private key.

Reuse [published AUTH evidence](r3-auth-run-result-2026-11-30.md) for prior selected listener/runtime and metadata success. These candidates use **fresh TLS-only controls**; they do not claim fresh SCRAM/metadata success or inherit behavioral validation from AUTH. The positive-control scope change from the original C6 TLS-plus-metadata proposal is explicit and must be reviewed before live acceptance.

The package includes Java/Python candidates, source hashes, public fixture/provenance, two disabled profiles, two suspended four-resource manifest sets, run/stop/custody limits and source/assembly records. No active GitOps root is changed. New source commit/authority/window/approval fields remain unset. Deletion and external notifications stay disabled; all four original Jobs and the completed AUTH Job are untouched. Last observed suspension is historical AUTH closeout; no new cluster state was queried.

Before live use: source review and compilation under the pinned runtime, behavioral validation of the PKIX/name classifier (including socket-aware algorithm constraints versus hostname causes), redaction/deadline/stop behavior, and new source publication/pinning. Then obtain specific execution authority and refresh applicable readiness. Neither case is closed; all nine remaining C6 gaps retain their previous runtime status. No commit/push occurred in this preparation task.
