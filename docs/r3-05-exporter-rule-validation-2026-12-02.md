# R3-05 exporter rules: offline correction and publication

The corrected disabled configuration passes **67 offline exporter checks and four offline configuration-guard tests**. The checks ran during the preceding validation task, not during this publication. No live test, sandbox call, workload, deployment or reload is part of this source checkpoint.

## Defect and correction

Original source: f64f088b9f58c3f2ec80e7410568668853561d3c. R3-05-METRICS-OFF-01 reproduced four exclusion failures: `evil.kafka.server` and suffixes on byte-rate, throttle-time and request-time were accepted by unanchored patterns. All twelve quota mappings now anchor the complete exporter input. The two health rules, four user-only principals, units, labels, metric names, 72-series bound and original rollback bytes are unchanged.

Corrected metrics.yml SHA256: `aaa220b84f530474d3664b2181b39d60277c7b67da35c051c97b0d76874e8cc7`.

## Evidence

- [Validation method and reproduction](../packaging/r3-quota-metrics/validation/README.md).
- [Before/after summary](../packaging/r3-quota-metrics/evidence/offline-validation/result.json).
- [Corrected 67-check result](../packaging/r3-quota-metrics/evidence/offline-validation/after-fix/result.json).
- [Four offline guard tests](../packaging/r3-quota-metrics/evidence/offline-validation/offline-safety.log).
- [Frozen corrected-file fingerprints](../packaging/r3-quota-metrics/evidence/offline-validation/final-review.json).
- [Disabled selection](../packaging/r3-quota-metrics/selection.disabled.json), [rollout/rollback procedure](../packaging/r3-quota-metrics/README.md).

The official upstream JMX Exporter1.5.0 artifact was executed as a collector library against local synthetic DynamicMBeans and temporary files. SHA256 `0315f3f657876302c6205a98d4036ec775dca529c5d0419ca60ee669c688239f`; SHA-512 matches pinned Strimzi0.51 source. The installed1.5.0.redhat-00001 variant was not executed, so vendor-binary and actual operator/projection/Prometheus behavior remain unqualified. Local forward reload, invalid-file last-good retention and exact rollback passed. Invalid/non-finite raw readings remain unavailable for physical-quota acceptance, not invented zeros.

## Publication and execution boundary

Preparation and validation receipts deliberately retain their original `commit_or_push:false` fields and source revisions. They describe those earlier phases. This checkpoint publishes the correction, tests and saved evidence separately; the coordinator verifies the final commit and remote blobs without rerunning the tests.

Deployment, execution, test, auto-sync, prune, deletion and external-notification gates stay disabled; future deployment commit remains null. The existing live GitOps owner path/file and Application pins are not changed. No newly registered Application or activation follows from this push. All client Jobs remain untouched and held; no fresh live-state assertion is made by Git operations. R3-05 remains PARTIAL until a separately authorized activation and correctly instrumented bounded quota run establish the remaining claim.
