# Qualification status — December 1, 2026

The shared sandbox solution is deployed; R1 tenant configuration and bounded R2 producer/consumer qualification are complete for their recorded scope. Registry role/schema checks and seven scoped security checks now pass: AUTH, KCA, KHOST, META, ADMIN, HCA and HHOST. These completed checks are reused, not scheduled to repeat.

**Five runtime items remain in the security/payload/quota area. This is not a count of all remaining project obligations.**

| Remaining item | Already available | Still needed for its claim |
|---|---|---|
| NET-K — Kafka network boundary | Disabled connection-only package and15previous offline observer checks | Fresh permitted/forbidden/permitted observations on the same broker; applicable policy/CNI/dataplane evidence that attributes the denial to the intended boundary. Negative peer needs its proposed separate namespace and narrowly scoped image access. |
| NET-H — sink network boundary | Same prepared observer; existing sink and label-based policy | Fresh permitted/forbidden/permitted observations on the same sink, complete policy/source-egress review and enforcement corroboration. Timeout/refusal alone cannot pass. No Kafka values needed. |
| SECRET — Kubernetes credential/workload authority | Scoped probe-SA10denials/3positive decisions, accepted trusted-owner harness contract | Actual tenant principal/admission/credential-access evidence if claiming hostile Kubernetes tenant isolation. The accepted owner-run sandbox can explicitly leave this broader claim NOT_CLAIMED; it must not be marked PASS or removed from the SRS. |
| R3-04 — payload limits | Historical2MiB smoke; disabled8-record/<10MB proposal | Current tenant-path capable adapter and bounded delivery/size-limit reconciliation under separately selected topic-data scope. Up-to10M workload is distinct from the current3MiB protocol ceiling. |
| R3-05 — quotas/fairness | Configured quotas and disabled bounded diagnostic proposal | Applicable same-broker/leader setup, selected offered load/fairness criterion and measured throttling/other-tenant effect. Configuration alone does not prove enforcement/fairness; topic data required. |

The smallest next zero-data increment is **prepare/refresh the bounded NET-H sink network-boundary packet**, reusing the existing observer and15offline results. It needs no new negative namespace and is independent of NET-K's image-pull prerequisites. It is not authorized or executed by this publication. Collect actual enforcement evidence; do not equate any connection timeout with isolation.

## Broader qualification and release

- **Recovery/no loss:** bounded restart/recovery and message/offset reconciliation for selected failure scope; obtain the applicable supplying-project owner/evidence reference for DEP-PERSIST-01. Preserve the no-loss/3hour objective and6hour retention. Reuse infrastructure survival evidence instead of duplicating that project's campaign.
- **Continuity/capacity:** the earlier100MB24hour run was owner-stopped and reconciled, not a24hourPASS. A completed final-stage continuity run remains;2TB/20TB capacity qualification requires an appropriate target/budget and is separate from this sandbox's low-volume qualification.
- **Operations/release:** monitoring collection, owner/custody, runbooks and rollback guidance exist. Demonstrate applicable dashboard/rule signals and join the selected acceptance evidence, limits and configuration into release sign-off. SMTP/email remains deferred; no notification test is required merely to preserve that decision. Other target-specific lifecycle, Registry restore/audience/serialization/outage or deployment claims need evidence only where selected; they are not silently accepted by these scoped probes.

No new user preference is needed to publish this checkpoint. Later execution needs the selected concrete scope/authority; payload/quota/recovery/continuity need a data/fault/window scope. Full production acceptance is not established. Gravitino is cancelled; Helm remains deferred.

## Current preservation record

The latest sealed HHOST receipt records all12Jobs suspended/active0, original11UID/resourceVersions unchanged, including all four R2 clients and HCA. Deletion and external notifications remain disabled. HHOST ran once (411ms client;7.46s external), typed1311 with passing surrounding404/1404 controls, noKafka/topicdata/credentials. Sink binding/trust/source/policies unchanged. See [HHOST results](r3-http-hostname-result-2026-12-01.md) and [current progress](../qualification/r3/progress.json).

This status consolidates saved evidence; publication performs no cluster refresh or tests. Earlier dated plans/reviews with larger remaining counts remain historical snapshots. All next-case packages remain disabled; no automatic continuation is armed.
