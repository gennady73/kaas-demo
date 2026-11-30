# Kafka CA/hostname compilation and source review

**Follow-up:** [Offline behavioral coverage now passed](r3-kafka-tls-behavioral-review-2026-11-30.md). Earlier compilation-only findings below are the historical snapshot; live deployment remains disabled.

**Offline compilation passed; tests were not run.** [Detailed review and evidence](../packaging/r3-kafka-tls-probe/compile-review.md).

Java compiled without diagnostics under cached target-base JDK21.0.12 with --release17. Python syntax compilation passed under3.9.25 without importing/executing the candidate. Source review tightened hostname classification to require the pinned JSSE DNS-mismatch origin, made suppressed close errors nonpassing, and replaced a Java-version prefix check with exact matching. Embedded disabled sources/profiles and hashes were updated; no AUTH evidence was changed.

There are **11 remaining qualification items** in security/payload/quotas: **9 security boundaries, 1 payload-limit case, 1 quota/fairness case**. AUTH is the one closed case from the original ten security cases. This compile/review prepares KCA/KHOST but closes no live qualification item. Behavioral classification/redaction/containment validation remains the next source-assurance action; no new acceptance cases were added.

Deployment/execution/deletion remain disabled, new Jobs suspended, and all four original client Jobs plus the completed AUTH Job untouched. No cluster/network access, tests, Kafka protocol requests or topic data occurred. No commit/push performed in this work step.
