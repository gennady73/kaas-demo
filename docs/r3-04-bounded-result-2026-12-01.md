# R3-04 bounded payload result — December 1, 2026

**Later resolution:** [quota correction, original-record reconciliation and fresh scoped PASS](r3-04-qualified-2026-12-01.md). The four pending values were later verified/committed without reproduction. This original attempt remains incomplete within its own deadline; its sealed capsule is unchanged.

**INCOMPLETE. One authorized attempt ran; all eight records were acknowledged, but the four 2 MiB values were not consumed by the 270-second consume cutoff. No automatic retry occurred.** R3-04 remains open.

The owner explicitly answered “Authorize the single R3-04 run,” superseding the earlier no-data instruction for this one attempt only. Runtime, source manifest, native executable and internal image digest were pinned to the [prepared runtime](r3-04-runtime-preparation-2026-12-01.md). Sources remain local/uncommitted against base8853878, with exact content hashes; no new Git publication is claimed.

| Evidence | Observed result |
| --- | --- |
| Scope | Four existing tenant topics; eight originals; 8,392,608 decimal value bytes |
| Producer | Eight actual delivery acknowledgements, offsets8 and9 in each topic; zero application retries |
| Consumer | Four 1,000-byte controls received with matching keys, sizes and SHA256, durable receipts and explicit commits |
| Boundary records | Four acknowledged 2,097,152-byte values lack receive/commit evidence; raw contents not independently read or verified |
| Initial canonical groups | All inactive; log start/end/committed8 in each topic |
| Final canonical groups | All inactive; log start8, log end10, committed9; lag1 per topic |
| Whole-client bound | Anchor16:44:23.071UTC; container16:44:24–16:48:53UTC; native completion270,126ms; below300s |
| Stop | One Pod, exit108 (`R304_INCOMPLETE_NO_RETRY`); Job failed as expected for incomplete acceptance, no retry |
| Cleanup | All eight handles closed; 24-event journal and697-byte completion fsynced and exported with matching hashes |
| Preservation | Original four R2 Jobs unchanged by UID/resourceVersion and suspended; new payload and two metadata observer Jobs suspended after termination |
| Infrastructure | Kafka Ready at final refresh; no topic/ACL/quota/broker/retention changes, deletion or external notifications |

The two short observer Jobs made metadata-only Admin observations, not producer/consumer traffic. The four original R2 Jobs never ran. The original successful R2 result remains valid for its scope.

All acknowledged offsets were within the retained log range at the final observation (16:50:26UTC). This is **not evidence of four lost broker records**. It is an incomplete consumption result: the four boundary values were unconsumed, with one outstanding offset in each group. Normal six-hour retention continues to apply. Neither no-loss/recovery nor full 2 MiB tenant-path qualification is established by this result.

The strict complete-run auditor rejects this capsule, as it must. A separate one-off partial reconciliation verifies the unmodified exported journal chain, expected generator/checksums, all eight ACKs, four raw-receipt/commit joins, actual lifecycle/image, final lag and original-Job preservation. It does not relax the complete-run criteria or fabricate missing receipts. The journal is13,034bytes; completion export SHA256 `da99073101198329f2f3ab408eb8c7162b915baed412f29a8c651a46c37f979d`. See [reconciliation](../qualification/r3/r3-04/bounded-run-2026-12-01/message-offset-reconciliation.json) and [stop record](../qualification/r3/r3-04/bounded-run-2026-12-01/new-Jobs-stop-record.json).

## Open finding: R3-PAYLOAD-LIVE-01

All controls were received/committed around33seconds; all ACK metadata was persisted around32.9seconds. No boundary receipt appeared before the consume cutoff. **The cause is not established.** The inspected native client retains a2,000ms socket timeout and6,000ms consumer session timeout while using4MiB fetch limits and existing65,536B/s principal quotas. Their interaction with large fetches is a specific investigation candidate, not a verified diagnosis. No timeout, quota, session or broker setting was changed during this attempt. k6's built-in network counters show0B because the extension owns Kafka IO; those counters are not ingestion accounting.

The next useful step is an offline review of the large-fetch path, timeout/quota interaction and available diagnostic capture, followed by a separately authorized finite consume-only reconciliation of the four original boundary IDs if still retained. Do not reset offsets, raise quotas, replay producers, delete topics or silently generate a replacement run to obtain a PASS. A fresh run cannot use a caught-up baseline while these four offsets remain outstanding. This is one finding, not an expansion of the qualification list.

One API status read timed out near termination; the subsequent read confirmed that the client had already stopped at16:48:53UTC. It does not establish a maintenance window or cause for the consumer behavior. Local collection guards were corrected to accept historical terminal Jobs as inactive and to preserve actual lagging final offsets rather than require a caught-up result. These corrections created no second producer/consumer attempt and changed no test outcome.

Sanitized capsule: `qualification/r3/r3-04/bounded-run-2026-12-01/`; metadata-only journals remain on the existing sandbox PVC with a seven-day minimum custody requirement, and an exported copy is in this shared workspace. No password, bearer, message body or private key is included. Per-run arming/config records are historical with expired anchors; the canonical package remains false-armed/disabled. The memory-only session is closed. No R3-05 or recovery/continuity workload is armed.
