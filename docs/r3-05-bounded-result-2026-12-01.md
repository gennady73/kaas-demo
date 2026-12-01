# R3-05 bounded quota/fairness result — December 1, 2026

**Partial qualification.** One bounded sandbox run reconciled all 3,983 originals (3,983,000 decimal value bytes), with no missing records, duplicate offsets or checksum mismatches and zero final lag. Tenant B remained responsive while tenant A experienced producer and consumer throttling. Full quota-pressure qualification remains inconclusive; no repeat was performed.

## Authority and executed boundary

The owner authorized bounded R3-05 tests using the corrected consumer limits, with approval required for disruptive changes or budget increases. Existing quotas were freshly checked and preserved: producer 65,536 B/s, consumer 262,144 B/s, requestPercentage 5. Both events topics had broker 0 as leader before execution and after completion, with two in-sync replicas. The audit topics received no data.

The run reused the R3-04 verified native image `sha256:02c732c28fcc233d5ae2f3a9de8f76662cfbd8960ebe9bf172bb33528410bcfb`, Kafka 4.2.0, k6 1.7.1 and confluent/librdkafka 2.14.0. Exact native API and per-VU instance behavior were inspected from the pinned source and installed k6 module source. No image was built. New JavaScript/launcher source was content-hashed over published base `34d5064b7d68c679bc64a25204db0a12242feed7`; these additions are local, not a published runtime commit.

Five fixed single-iteration VUs ran two A producers sharing one principal, one B producer, a delayed A consumer and a B consumer. Producers used synchronous actual delivery acknowledgements, no compression, no application retry or catch-up. Value payloads were 1,000 deterministic ASCII bytes. Durable journal intent/ACK/receipt/commit events bind plan, identity, value checksum and offsets. Candidate slots skipped for lateness were never sent and are not missing records. See the exact plan and executed manifest in the capsule.

The traffic ceiling was 4,000,000 original value bytes; the finite plan permitted at most 3,993,000. The client finished in 245.637 seconds against a 300-second budget. Existing resource envelope: one client Pod, requests 100m CPU/256Mi, limits 1 CPU/1Gi, existing evidence PVC. Metadata observers ran sequentially around the workload; no new PVC, quota, broker, network-policy or Argo change occurred.

## Measured results

| Role | Acknowledged or received/committed records |
|---|---:|
| A producer 1 | 1,500 acknowledged |
| A producer 2 | 1,500 acknowledged |
| A consumer | 3,000 received and committed |
| B producer | 983 acknowledged |
| B consumer | 983 received and committed |

Ten of B's 993 scheduled candidate slots were skipped before admission. All 983 admitted B records were delivered. A's 3,000-record backlog was drained. Positive SDK throttle samples on broker 0: A1 42, A2 40, A consumer 6; neither B role reported a positive sample. These are SDK samples, not independent broker quota-type counters.

B end-to-end p95 was **12 ms** in every phase: baseline (163 samples), producer pressure (244), recovery (163), consumer backlog (236), post-drain (96), tail (81). Each exceeded the 30-sample floor and met the coordinator-selected existing proposed diagnostic threshold `max(2 × baseline p95, 1000 ms)`. This threshold is not separately accepted as a production SLO.

Final canonical committed/log-end offsets: A events 3012/3012, B events 995/995; both audit topics remained 12/12. All four groups had zero active members at the final metadata snapshot. An independent offline auditor joins five exported hash-chained journals, actual delivery traces, complete record checksums, contiguous offsets, final metadata, image identity and Job termination.

## Why R3-05 is not fully closed

The maximum observed A dispatch window contained **621,000 original value bytes in ten seconds**, below the conservative 655,360-byte producer pressure guard. Synchronous SDK backpressure and protocol overhead distinguish actual admission from the higher declared schedule. Kafka's charged protocol bytes differ from original values. This evidence neither proves failure to enforce the quota nor qualifies its exact byte threshold. We retained the unmet guard rather than retroactively changing the criterion or counting skipped slots as traffic.

The SDK combines byte-quota and request-quota throttling. The installed exporter exposes health rules, with no quota-type series; requestPercentage remains 5. Consequently producer/fetch throttling is verified, but independent byte-versus-request attribution is open. Arbitrary distinct client-ID aggregation, continuous leader placement, production throughput and fault recovery were not qualified. Any follow-up should first resolve measurement/accounting offline; enabling new metrics that roll brokers or increasing budgets requires owner approval. No follow-up is armed.

## Preservation, evidence and offline checks

The four original client Jobs retain exact UID/resourceVersion and remain suspended with no active Pods. All five new Jobs (one data workload plus four metadata-only observers) are now suspended and inactive. Kafka spec/generation and broker Pod UIDs are unchanged; all four tenant KafkaUser specs/UIDs are unchanged. Canonical package flags remain false and its Job suspended. Deletion and external notifications remain disabled. The memory-only credential session is closed, with no persistent credentials written.

The first post-run metadata collector omitted k6 stderr and therefore could not extract final offsets. A second **metadata-only** observer forwarded both streams and captured all four final offsets. This did not repeat the data workload. The failure marker and executed collection source are retained; the final independently audited metadata comes from the second observer.

Offline validation: 16 core behavior cases, 8 auditor/capsule cases and disabled-package/resource checks passed. Capsule mutation tests reject nonzero final lag and missing delivery traces, and prevent absent throttle evidence or an unmet pressure guard from becoming PASS. These are automated offline checks by C0, not an independent human review. Raw journals/logs are sanitized metadata; no credentials or payload bodies are exported.

Evidence: [result](../qualification/r3/r3-05/result.json), [audit](../qualification/r3/r3-05/run-2026-12-01/audit.json), [preservation](../qualification/r3/r3-05/run-2026-12-01/preservation.json), [disabled package](../packaging/r3-quota/client.disabled.yaml). Retain sandbox evidence at least seven days, with an exact exported second copy under the shared workspace's `docs/reviews/r3-05-2026-12-01`. No commit or push was performed for this execution request.

## Partial-checkpoint publication

The owner subsequently requested publication of this result, scripts and regression tests. The sealed execution capsule retains its historical local/unpublished labels and exact bytes; the containing checkpoint publishes those matching sources. No test, build or sandbox command is repeated, and no live configuration changes. The existing source and image provenance are unchanged. See `r3-05-publication-2026-12-01.md`.
