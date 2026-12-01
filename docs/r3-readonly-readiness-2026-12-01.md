# Read-only authority, monitoring and release refresh — December1

**The recorded sandbox deployment is healthy for its existing scope:** ten KaaS ArgoCD Applications Synced/Healthy with automatic sync off, Kafka Ready, OpenShift4.21.42, and all18named qualification Jobs unchanged/suspended. This refresh created no workload, Secret, token, resource change, sync, upgrade, email, Kafka protocol request or topic value. HTTPS owner access was memory-only and CA verified; no browser login test was repeated.

## Current monitoring evidence

Three logical broker scrape targets were up/fresh, maximum observed sample age22.841seconds. Existing last5minute history had10samples per target and minimum up1. All five selected gauge families/15series were observed, active controller sum1.0, current fault gauges zero. Prometheus configuration remains24hour retention; four user-workload PVCs are Bound at24GiB total. No rule/routing/configuration was deployed or modified; no notification was sent. Kafka namespace PrometheusRule inventory was0; alert/fault/overload delivery/evaluation is not qualified by raw healthy metrics.

The passive24hour query returned[810.0, 809.0, 810.0]scrape samples per current series and all three retained23hour-offset samples. At30second scrape interval, this does **not** demonstrate uninterrupted collection. The gap extract below captures absent returned evaluations at60second steps; Prometheus lookback/HA dedup affect precision. It is monitoring visibility evidence, not proof of broker outage, maintenance, data loss or successful24hour producer/consumer continuity. No outage cause was inferred.

- kaas-dev-dual-role-2: 411 retained evaluations; gaps [{"last_evaluation_UTC": "2026-11-30T14:27:15+00:00", "next_evaluation_UTC": "2026-12-01T07:38:15+00:00", "evaluation_gap_seconds": 61860.0, "last_scrape_timestamp_before_gap": 1796048560.806, "next_scrape_timestamp_after_gap": 1796110690.806}]
- kaas-dev-dual-role-1: 410 retained evaluations; gaps [{"last_evaluation_UTC": "2026-11-30T14:27:15+00:00", "next_evaluation_UTC": "2026-12-01T07:39:15+00:00", "evaluation_gap_seconds": 61920.0, "last_scrape_timestamp_before_gap": 1796048541.749, "next_scrape_timestamp_after_gap": 1796110731.749}]
- kaas-dev-dual-role-0: 411 retained evaluations; gaps [{"last_evaluation_UTC": "2026-11-30T14:27:15+00:00", "next_evaluation_UTC": "2026-12-01T07:38:15+00:00", "evaluation_gap_seconds": 61860.0, "last_scrape_timestamp_before_gap": 1796048542.435, "next_scrape_timestamp_after_gap": 1796110672.436}]

## Scoped authority review

For the actual new NET-K source SA in kaas-r3-negative-peer,17additional canonical-group authorization reviews denied the listed sensitive Secret-list/watch, workload/exec/attach/log/token/RBAC/bind/escalate/impersonation capabilities. The exactrunner-image allowed control and otherimage/Secret-get denials were inherited from the NET-K preflight rather than repeated. Existing single-image Role/Binding metadata matches its narrow contract. No Secret contents were accessed, token minted or hostile workload created.

This source is a network-probe principal, **not an invented tenant principal**. Policy simulations/its tokenless restricted Pod do not prove every tenant mount/admission path. The full SECRET row remains OPEN if claiming hostile Kubernetes tenant isolation; the accepted trusted-owner sandbox can retain NOT_CLAIMED for that broader claim without pretending PASS. No new preference is needed simply to preserve the already accepted owner-only boundary.

## Release evidence and remaining limits

Fresh public App/source pin, operator CSV, Kafka spec, PVC and ArgoCD RBAC/status references are in the capsule. ArgoCD is Available and server/SSO/controller components Running; the owner group mapping is present. This is API/configuration evidence, not a new SSO browser or production compatibility test. No version was upgraded. The resource inventory describes the AWS gp3 sandbox; it does not establish target VSAN/ODF persistence or production support.

The new network source7metadata/OVSDB plus3stagehint regressions passed once; prior15observer and completed suites were not repeated. Independent NET-K is scopedPASS; NET-H remains collector-stopped/inconclusive, with a corrected v2 packet prepared **disabled** and not restarted. Four general runtime area items remain: NET-H, full SECRET, payload, quotas. Recovery/no-loss, final continuity/capacity and operational/release acceptance remain separate. SMTP/Helm stay deferred; Gravitino cancelled. The current healthy deployment is not full service/SRS sign-off.

The [sealed read-only capsule](../qualification/r3/r3-02/autonomous-readonly-2026-12-01/) and byte-identical coordinator copy `docs/reviews/r3-autonomous-readonly-2026-12-01/` retain exact queries/results, source/principal/permission/configuration snapshots and final18Jobpreservation. Artifact receipt `docs/reviews/r3-autonomous-readonly-validation-2026-12-01.json`; at least7daycustody, no automaticdeletion. C0 source/artifact assessment is not independent concurrence. Local/unpublished; credential-session descriptor closed.
