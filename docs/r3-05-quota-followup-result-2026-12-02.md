# R3-05 bounded quota/fairness follow-up — December 2, 2026

**PASS for the selected bounded sandbox quota/fairness criterion.** One data attempt completed in246.135 seconds using3,986,000 original value bytes. All3,986 admitted records were acknowledged, received, checksum-verified and committed; final group lag is zero. Tenant B's p95 stayed between12 and15ms while tenant A experienced separately observed Produce and Fetch byte-quota throttling. No positive Request-throttle sample was observed. No further run is armed.

This closes the scoped sandbox R3-05 measurement/fairness gap. It does not establish production throughput/SLOs, arbitrary client-ID coverage, exclusive per-request throttle causality, recovery or24-hour continuity. The remaining qualification areas are R3-07, R3-08 and R3-09.

## Authority, inputs and scope

The owner authorized one bounded quota/fairness follow-up using the activated metrics. Readiness checked Kafka Ready/current generation, four Ready KafkaUsers with producer65,536B/s, consumer262,144B/s and requestPercentage5, the three Ready broker image identities, the exact Synced/Healthy observability source and corrected metrics hash, exporter reload/error counters, held original clients and zero active Jobs. Metadata-only observers verified both event topics' partition0 leader0, RF2/ISR2, empty groups and no lag.

Runtime image remains `image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r304-runner@sha256:02c732c28fcc233d5ae2f3a9de8f76662cfbd8960ebe9bf172bb33528410bcfb`. Native binary/source/plan hashes were checked by the existing launcher/binder, and actual terminal image identity was checked by the saved-data auditor. Monitoring uses the package0318e3e source575a90f with its inline patch, activated in the preceding stage. No image rebuild, quota/configuration change, new PVC, resource-limit increase or broker restart was needed.

The existing finite five-role schedule and criteria were reused: two tenant-A producers sharing one user budget, one tenant-B producer, tenant-A backlog drain and tenant-B continuous consumption. The original300-second/4,000,000-byte ceiling and3,993,000-byte planned maximum were preserved. Runtime application retries remain0; the data Job has backoffLimit0 and activeDeadlineSeconds295. Metadata observers before/after sent no topic values. The three new Jobs ran sequentially and are now suspended after completion.

### Necessary run-local correction

The original core guard required the two tenants' absolute starting offsets to be equal. Current offsets were3012 and995; both were valid committed log ends with no group members. The run-local source replaced that equality with independent nonnegative safe-integer validation. Every finite schedule, record cap, deadline and sender/consumer path remained unchanged. No offset was reset. The original canonical package and sealed earlier evidence were preserved.

Before execution, the original16 offline core scenarios passed against the corrected copy, along with the unequal-offset positive case and8 invalid baseline cases. Three additional offline typed-review regressions passed: separate Produce/Request classification with undefined averages retained, wrong-user rejection and negative-gauge rejection. This source correction and its new hashes are saved in the execution capsule; it is not misrepresented as the old unmodified source.

## Delivery and offset reconciliation

| Stream | Start committed/end | Admitted = ACK = receipt = commit | Final committed/end | Final lag/members |
|---|---:|---:|---:|---:|
| Tenant A events | 3012 | 3000 (1500 per producer) | 6012 | 0 / 0 |
| Tenant B events | 995 | 986 | 1981 | 0 / 0 |
| Both audit topics | 12 each | 0 | 12 each | 0 / 0 |

Missing records, duplicate offsets/receipts and checksum mismatches among admitted records: **0**. Seven tenant-B schedule slots were skipped before admission by the existing5ms late-slot policy; they were never attempted Kafka messages. The plan is a maximum, not a promise to admit3993 records. Skipped scheduling candidates are distinct from lost admitted records. No ambiguous/failed admitted outcome was found.

The existing saved-data auditor checked durable journal seals, per-record intent/ACK/receipt/commit joins, checksums, contiguous per-topic offsets, terminal image identity, full client wall time and final empty groups. The unchanged auditor retains its historical `INCONCLUSIVE_SCOPED_QUOTA_DIAGNOSTIC` disposition because it still applies the old value-only pressure check and has no typed-metric input. That disposition is preserved in `original-audit.json`; the new result explicitly combines its integrity/fairness findings with the corrected pressure calculation and separately captured typed broker evidence.

## Typed quota measurements and fairness

The collector captured23 sets of direct metrics from all three existing exporter endpoints, approximately12 seconds apart including request time, without exporter errors or an instrumentation stop. Observations preserve broker identity and request/response wall-clock brackets. The selected shared broker0 exposed all16 relevant user/type/attribute combinations as their entities became active. Active-entity byte-rate and Request-utilization readings had bounded initialization deadlines; no separate warmup or extra traffic was added. The pre-run frozen measurement contract explicitly replaced the earlier idle-sensor availability stop with this bounded initialization using the existing schedule. Undefined throttle averages remained undefined.

| Selected broker0 observation | Tenant A producer | Tenant A consumer |
|---|---:|---:|
| Maximum sampled byte-rate | 67,228.36B/s Produce | 254,887.12B/s Fetch |
| Maximum sampled byte-throttle average | 156.14ms Produce | 2167.60ms Fetch |
| Maximum sampled Request utilization | 3.09% | 2.21% |
| Positive Request-throttle observation | None | None |

Produce and Fetch throttling were positive in their matching activity phases. Request utilization remained below the selected5% in the observed samples. Request-throttle averages were NaN/undefined, not numeric zero. Therefore the typed evidence establishes observed byte-quota throttling separately from Request quota measurements; it does not claim a complete event-level proof that no request was ever request-throttled between samples. Tenant-B byte-throttle averages were also undefined and were not turned into zero-throttle negative controls.

The source-backed protocol calculation gives a690,086-byte lower bound inside one fully contained10-second invoke-to-ACK window, above the nominal655,360 bytes. It includes original values, UTF-8 keys and61-byte independent batch headers under the inspected compression=none/queue1/sequential-ACK path. It is a DERIVED lower bound, not packet capture or reconstruction of Kafka's smoothed quota windows. Typed Produce-throttle observations corroborate actual byte pressure. Tenant A's measured starting backlog was3,000,000 original value bytes, above the selected2,621,440-byte backlog criterion; typed Fetch throttling was observed during drain.

| Tenant-B phase | Samples | End-to-end p95 |
|---|---:|---:|
| Baseline | 163 | 12ms |
| Producer pressure | 245 | 12ms |
| Recovery | 163 | 12ms |
| Consumer pressure | 239 | 14ms |
| Post | 95 | 15ms |
| Tail | 81 | 13ms |

Every phase exceeded the30-sample minimum and stayed below the existing `max(2 × baseline p95,1000ms)` sandbox criterion. Shared leader0 and full ISR were verified before and after, with matching broker metrics; continuous absence of transient leader churn is not claimed. Absolute sampled rate peaks are not instantaneous hard-cap guarantees.

## Containment and custody

All48 preexisting Job UID/resourceVersion/suspension/active snapshots were preserved, including the original four suspended client Jobs. All three new Jobs completed and were suspended; zero Jobs remain active. Kafka spec/generation, broker Pod UIDs/images/annotations/restart counts and all four KafkaUser UID/specs/quotas were preserved. Final exporter/health readback showed no scrape errors, no under-replicated/under-minISR/offline counts and exactly one active controller. Deletion and external notifications remain disabled. No resources were deleted, no existing Job was unsuspended and no automatic retest was configured.

The verified-TLS session used the supplied credential in a memory-backed kubeconfig only and closed it after final Job checks. Evidence retention follows the accepted seven-day sandbox custody contract, with a checksummed exported second copy in the shared project workspace. This run did not create a cleanup task or delete earlier evidence.

[Execution capsule](../qualification/r3/r3-05/followup-2026-12-02/) contains `result.json`, plan/runtime/source hashes, executed source and manifests, lifecycle/log, five durable journals and their export receipt, before/after topology and offsets, typed observations/review, protocol supplement, preservation receipts, offline regression logs and observer source. Shared review copy: `docs/reviews/r3-05-quota-followup-2026-12-02/`. No commit or push occurred in this execution stage.

Next: obtain the inherited DEP-PERSIST-01 owner/scope/evidence and select/approve bounded R3-07 recovery coverage. R3-08 still needs the final uninterrupted24-hour/100MB run; R3-09 needs consolidated limitations and owner acceptance. None is automatically started by this result.
