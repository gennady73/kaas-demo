# Dashboard-only monitoring activation — December 1, 2026

**Completed:** postmaintenance readiness passed and one manual Argo CD sync activated the nine recording expressions from `8dffad4b5271c31e25f09d9ceac0dd034452947a`. Both rule groups report healthy evaluation and expected normal values. All eleven KaaS Applications are manual/Synced/Healthy. No live tests, Kafka topic data, external notifications, deletion or broker rollout occurred.

## Readiness and execution

CA-verified admin authentication used an owner-supplied token in a memory-only kubeconfig. The session is closed and no credential was persisted. GET-only readiness confirmed Ready nodes/relevant operators, Kafka and tenant CRs, inspected service/monitoring Pods and Bound claims. All three broker scrape targets were up/fresh; five gauge families yielded fifteen healthy broker values, with exactly one active controller. Evidence free-space/deployment series were present and no intended recording-name collisions existed. Existing namespace/rule selectors select both user projects through user-workload Thanos Ruler; retention remains24h.

The rules use own-project broker metrics or own-project core PVC/deployment metrics. They do not have the `leaf-prometheus` label, which would restrict evaluation to the user Prometheus data plane. This follows the [OpenShift4.21 user-project/core-metric evaluation model](https://docs.redhat.com/en/documentation/monitoring_stack_for_red_hat_openshift/4.21/html-single/monitoring_key_concepts/index). Live CR selectors, actual source series, generated outputs and the rule-health API corroborate the selected plane. No platform recording rule or monitoring CR spec was changed.

Argo CD directory mode skips `.yaml.disabled` files; see the [versioned directory filename filter](https://raw.githubusercontent.com/argoproj/argo-cd/v3.5.6/reposerver/repository/repository.go). The necessary six-file activation wrapper was therefore published at **`a7470afbeeb781f108efa3cb4fafc5979a4187f5`**. It adds one explicit Kustomization selecting the two unchanged original files, a narrow bootstrap and manual Application template. Both original rule files remain byte-for-byte identical to8dffad4. That pin supplies the expressions; the new commit supplies rendering/registration only.

New Application: `openshift-gitops/kaas-dashboard-recordings`; source path `packaging/r3-maintenance-offline/monitoring`, pinned to full a7470af. A new AppProject permits only PrometheusRule resources in `kaas-kafka` and `kaas-demo`. Two namespace Roles/RoleBindings add create plus named update/patch to the existing controller. Read/list/watch already existed; delete and unrelated-name patch remained denied. Namespace-level create cannot be restricted by resourceNames; the accepted trusted-owner source/project boundary is retained. No wildcard, Secret or cluster-scope write grant was added.

All eight proposed objects passed server dry-run. After creating six bootstrap objects, Argo comparison showed **exactly two PrometheusRules** and no extra resources. One scoped manual sync succeeded with prune=false, force=false and retry limit0. Automatic sync is absent, no deletion finalizer/hook was introduced, and rules were applied by Argo rather than a direct rule apply. Existing ten Application specs/source pins were unchanged.

## Verified recordings and how to view them

In the OpenShift console, open **Observe → Metrics** and query these metric names. These recordings are available to graph in the existing interface; no new custom dashboard, Grafana or Pod was installed.

| Recording | Normal observed result |
|---|---|
| `kaas:broker_scrape_problem` |0|
| `kaas:broker_family_missing` |0|
| `kaas:broker_under_min_isr` |0|
| `kaas:broker_under_replicated` |0|
| `kaas:broker_offline_partitions` |0|
| `kaas:broker_active_controllers` |1|
| `kaas:evidence_available_bytes` |999,993,344bytes|
| `kaas:evidence_replicas_available` |1|
| `kaas:evidence_series_missing` |No sample while both input families are present|

All results carry `kaas_service="kaas-dev"` and `kaas_use="dashboard-only"`; namespace labels are enforced by the evaluator. Eight names materialize in the healthy state; the ninth is intentionally an absent-series guard. Its empty result alone cannot establish health—inspect the two evidence gauges and rule-evaluation health too. Direct per-recording selector queries measured maximum sample age **26.956seconds** at the saved check. The existing rules API reported both groups and all nine expressions health=ok with no lastError. These are normal post-sync observations, not injected-fault or notification tests.

Example freshness query for one recording:

```promql
time() - timestamp(kaas:broker_active_controllers{kaas_service="kaas-dev",kaas_use="dashboard-only"})
```

The first combined freshness query returned HTTP422 because `timestamp` dropped metric names and produced duplicate label sets. This was a verification-query construction error; no broker/query-service outage is inferred. The diagnostic and failed-stage receipt are retained. Name-preserving and then direct per-recording checks completed without resyncing or changing the deployed rules. Direct selector results are the authoritative freshness evidence; transformed-expression timestamps are not relied on.

## Preservation and limits

All four existing R2 client Jobs retained exact UID/resourceVersion, suspend=true and active0 across baseline/final/close reads. There were no active test-namespace Jobs. Kafka spec/generation and Ready status were preserved. Kafka/demo Pods and monitoring Pods retained UID/start/restart state; no new Pods, PVCs, broker rollout, resource request or monitoring CR spec change occurred. New records consume existing evaluator CPU/series storage; incremental runtime cost was not measured.

Both KaaS namespaces have no alert entries or AlertmanagerConfig routes. All new expressions are record-only; no receiver/SMTP/webhook configuration or notification test was added. External KaaS notifications and deletion remain disabled. Existing platform alert behavior was not changed or globally disabled by this task. The controller received no delete permission; prune=false and no explicit deletes were used.

The payload/quota/recovery/continuity deployment/execution flags remain false. No native client, producer/consumer, metadata probe or Kafka protocol call was run. This completes the selected collection/dashboard-recording activation milestone. Wider monitoring coverage, operational response/release acceptance, payload/quota, recovery/no-loss and continuity/capacity remain separately scoped; no production or fault/notification acceptance is inferred.

## Evidence and publication

[Result](../qualification/r3/r3-03/dashboard-activation-2026-12-01/result.json), readiness/dry-run/permission receipts, exact scoped sync, source hashes, rule-health/metric readbacks and preservation/closeout are saved under `qualification/r3/r3-03/dashboard-activation-2026-12-01/`. Credential-free stage sources are archived for audit, not automatic replay. Seven-day minimum custody and a shared-workspace second copy apply; that copy is not an independent failure-domain backup.

The necessary activation wrapper was published at a7470af. This execution report, result capsule and current-status updates are included in the owning results-publication commit. Sealed acquisition-time local/uncommitted labels are preserved as historical evidence. Earlier sealed offline evidence remains unchanged. C0 technical verification is not independent reviewer concurrence.
