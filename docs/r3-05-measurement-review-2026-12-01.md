# R3-05 measurement resolution and disabled follow-up

December 1, 2026. **Offline method corrected; live byte-quota attribution remains open.** No sandbox access, workload, configuration change, deletion or notification occurred. The earlier sealed result and partial disposition remain unchanged.

## Resolved accounting mismatch

The original diagnostic compared original value bytes with a broker quota. Kafka 4.2.0's Produce path charges request size, while the application accounts only original values. Request and bandwidth enforcement feed a combined response throttle. Thus positive SDK throttle does not identify the binding quota.

The saved native source fixes compression to none and queue capacity to one, and each producer waits for its actual delivery acknowledgement before enqueueing another record. Under that inspected path each acknowledged record has its own batch. Kafka's batch-header field widths independently sum to **61 bytes**. Counting value bytes, UTF-8 key bytes and this header gives a conservative serialized lower bound. Record varints and request framing only add bytes. This is a source-backed calculation, not packet capture or a broker sensor reading.

The supplemental calculation uses only records whose entire application invoke-to-ACK interval fits inside the selected half-open 10-second window. It therefore excludes boundary-straddling requests and skipped candidate slots. Its source assumptions and clock boundary remain explicit.

| Quantity in elapsed [65,009, 75,009) ms | Bytes |
| --- | ---: |
| 619 original values | 619,000 |
| UTF-8 keys | 33,825 |
| 619 independent batch headers | 37,759 |
| Conservative protocol lower bound | **690,584** |
| Nominal 65,536 B/s multiplied by ten seconds | 655,360 |

The lower bound exceeds the nominal amount. This explains why the prior value-only guard was not a valid stand-alone test of protocol pressure. Kafka's internal sampling windows and timing are not reconstructed, so the calculation does not establish an exact violation or a measured broker quota rate. **The original audit is not retroactively promoted to PASS.** Its verified record integrity and B fairness observations remain useful.

The six new offline regression cases pass: header arithmetic, fully-contained/half-open intervals, UTF-8 accounting, empty input, invalid boolean/negative/interval inputs, and the saved real capsule. The earlier capsule's failed first test expectation was corrected before the final successful offline run; no runtime source or evidence changed. The old test suites were not rerun. The supplemental tool invokes the saved-data auditor without Kafka access.

## Smallest follow-up after maintenance

Stage 0 is a **disabled read-only availability check**, bounded to 120 seconds and at most 20 reads, with zero original bytes, zero new Jobs and zero new PVCs. Refresh original Job suspension, Kafka health/current quotas and existing monitoring/exporter configuration. Look for separate broker-side Produce, Fetch and Request quota series for the exact tenant entity and broker. Do not interpret missing or stale series as zero. Existing saved exporter configuration has only health rules, so absence is expected unless another existing route exposes the required metrics.

Required attributes: Produce/Fetch `byte-rate` and `throttle-time`, Request `request-time` and `throttle-time`, with exact user/client or explicit user-only entity, broker and timestamps. Kafka4.2's documented MBeans distinguish these classes. Broker-wide request histograms and combined SDK samples cannot substitute for tenant quota series.

**If typed metrics are absent, stop before data.** Prepare a narrow metrics exposure change for review. Do not automatically enable remote JMX, restart brokers, change requestPercentage or quotas, increase a resource/traffic budget, or modify existing health rules. A broker rollout or other disruptive action requires the owner's approval. Exact exporter-rule matching and installed-build behavior need the restored environment before any such change is proposed as ready to apply.

If existing typed metrics are available, the smallest data follow-up reuses the finite five-role diagnostic with the same image, one attempt, <=300 seconds and <=3,993,000 planned original value bytes under the existing4,000,000 ceiling. Regenerate only a unique run ID, current start offsets and source/plan hashes after read-only readiness. Freeze the new typed-evidence criterion before execution; keep the previous fairness threshold. Require matching shared leader, complete positive/negative observations, typed principal/broker timestamps, unchanged original Jobs, full ACK/receipt/commit/offset reconciliation and all new Jobs held afterwards. Capturing a negative throttle observation alone does not prove quota enforcement. No second run is authorized or armed by this document.

The disabled [selection](../packaging/r3-quota/followup/readiness.disabled.json) defines these stop boundaries. It is a preparation contract, not a runnable/validated live collector. A read-only metrics inventory may establish the live prerequisites; it cannot manufacture missing historical typed counters.

## Evidence and source references

[Supplement](../qualification/r3/r3-05/measurement-review-2026-12-01/supplement.json), [offline regressions](../qualification/r3/r3-05/measurement-review-2026-12-01/offline-tests.log), and [versioned source review](../qualification/r3/r3-05/measurement-review-2026-12-01/primary-source-review.json).

Primary references: [Kafka4.2 Produce/Fetch quota selection](https://raw.githubusercontent.com/apache/kafka/4.2.0/core/src/main/scala/kafka/server/KafkaApis.scala), [batch format](https://raw.githubusercontent.com/apache/kafka/4.2.0/clients/src/main/java/org/apache/kafka/common/record/DefaultRecordBatch.java), [quota monitoring](https://kafka.apache.org/42/operations/monitoring/). Reviewed December1. Existing source/image pins and all65 sealed original fingerprints are preserved. The owner requested publication on December 2; the owning checkpoint publishes this offline review without changing the sealed original result or enabling the follow-up.

## Publication boundary — December 2

Publication reuses the saved six-case offline regression result. Static checks verify the original65 evidence fingerprints, four supplemental fingerprints, the exact shared supplemental copy and four source pins. No tests, image builds, sandbox commands or live changes occur. Jobs retain their last recorded suspension; deletion and external notifications stay disabled. The presentation itself remains in the shared workspace and is outside this repository commit.
