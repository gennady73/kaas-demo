# R3-05 quota-metric configuration prepared

**Prepared only, disabled, not deployed and not tested.** The [package](../packaging/r3-quota-metrics/README.md) adds narrowly scoped Produce/Fetch bandwidth and Request utilization/throttle metrics to the existing manual observability ConfigMap. Its two health rules are preserved. No client Job, quota, broker specification, resource allocation, listener or PodMonitor changes.

Four user-only principals, three metric families, six readings per user per broker; at most72 additional quota series across three brokers. No client-ID label expansion or wildcard catch-all. Gauge units remain bytes/second, percentage and average milliseconds. Missing sensors remain unavailable, not zero.

The live exporter identifies1.5.0.redhat-00001. Upstream Strimzi0.51/JMX Exporter1.5 source supports ConfigMap projection and hot reload without a metrics-content-driven broker restart. The running mounts match that path. **Zero restarts are expected, not runtime-proven.** The package records source/pin/identity evidence and the observed CSV3.2.1-10 versus image3.2.1release12 identifiers. No patch/upgrade is inferred.

[Selection](../packaging/r3-quota-metrics/selection.disabled.json), [candidate](../packaging/r3-quota-metrics/candidate/metrics-configmap.yaml.disabled), [diff](../packaging/r3-quota-metrics/candidate/metrics.diff), [rollback](../packaging/r3-quota-metrics/rollback/metrics-configmap.yaml.disabled) and [source review](../packaging/r3-quota-metrics/evidence/primary-sources.json) are included in this source checkpoint. The package README defines the exact existing GitOps owner/path, later pinned manual activation, read-only observation and rollback. No active root references the new package.

A future activation must preserve broker/Job identities and health. Unexpected restart, parse/scrape failure, health loss, entity/cardinality drift or resource pressure stops progress. Restore the captured original through the same approved GitOps owner. A fallback restart, budget increase or broader exposure requires separate approval; none is armed.

Quota sensors can expire while clients are idle. Before a later pressure phase, a revised run plan must explicitly handle its already-budgeted positive/baseline sensor-initialization phase and valid typed measurements, under the unchanged <=4MB/300s envelope. This proposal does not override the earlier stop-before-data gate or authorize a warm-up/test. Metric configuration activation and R3-05 qualification remain separate.

All held client Jobs remain untouched/suspended; eight read-only metadata requests verified48 Job states unchanged/active0, and one self-metric read identified the exporter. No unit/regression/live tests, compile, server dry-run, deployment, sync, data, deletion, external notification, commit or push. R3-05 remains PARTIAL.


## Source publication boundary

This checkpoint publishes the disabled proposal, exact rollback, rollout procedures, source references and saved preparation evidence. It does not apply the candidate to the existing owning GitOps path, set a future deployment commit, repin/sync Argo CD or run any checks against Kafka. The preparation-time static-review record and its `commit_or_push:false` field describe that earlier preparation phase; publication is verified separately by the coordinator. All deployment/execution/test gates remain false. Java regex matching and vendor hot reload remain unexercised. R3-05 stays PARTIAL.
