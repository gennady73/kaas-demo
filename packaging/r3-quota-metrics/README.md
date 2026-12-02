# R3-05 narrow quota metrics: prepared only

**Not deployed. No tests executed. All client Jobs remain held.** This package is outside every active Kustomize/Application root. `selection.disabled.json` keeps deployment, execution and tests disabled. There is no new Application, Kafka CR patch, PodMonitor, listener or workload.

The current exporter exposes health only. This proposal changes only `data.metrics.yml` in the existing `kaas-kafka/kaas-dev-r3-jmx-metrics` ConfigMap, owned by the manual `openshift-gitops/kaas-demo-observability` Application. Both existing health mappings remain intact.

## Files

| File | Purpose |
|---|---|
| `candidate/metrics-configmap.yaml.disabled` | Proposed replacement desired ConfigMap, not applied |
| `candidate/metrics.yml.proposed` / `metrics.diff` | Readable rule content and exact append-only diff |
| `rollback/metrics-configmap.yaml.disabled` | Original desired ConfigMap with the exact captured metrics.yml bytes |
| `rollback/metrics.yml.original` | Byte-for-byte baseline for reversal/hash comparison |
| `selection.disabled.json` | Scope, pins, identity/hash guards and disabled gates |
| `metric-queries.promql` | Read-only query examples, not executed |
| `evidence/` | Sanitized installed/version/source/static-review records |

## Exact scope and mapping

Only four literal principals match: `kaas-sbx-a-producer`, `kaas-sbx-a-consumer`, `kaas-sbx-b-producer`, `kaas-sbx-b-consumer`. Match the **user-only** quota entity. Do not export per-client-ID, user/client pairs, default/anonymous/global entities or arbitrary users. This matches the selected KafkaUser quota scope, rather than treating two clients under one user as separate budgets. A more-specific out-of-band quota override would require separate effective-quota review, not silently broadened rules.

Kafka4.2 JmxReporter omits tags with empty values; a user-only entity therefore has `type` and `user` properties, without `client-id`. Each mapping has two property-order variants. The variants represent the same metric and do not add another entity dimension.

| MBean type | Attribute | Prometheus family | Unit |
|---|---|---|---|
| Produce / Fetch | byte-rate | `kaas_kafka_quota_byte_rate` | bytes/second, already a rate |
| Request | request-time | `kaas_kafka_quota_request_time_percent` | percentage; compare 5 with configured requestPercentage5 |
| Produce / Fetch / Request | throttle-time | `kaas_kafka_quota_throttle_time_milliseconds` | average duration in milliseconds, not a cumulative counter |

All are GAUGE. Each has `quota_type`, `quota_user`, `quota_scope="user"`. Preserve scrape `namespace`, `pod`, `instance` and timestamps; map broker0/1/2 to the three pinned broker Pods. Do not aggregate brokers away, take rate() of these rate/average gauges, divide request-time by100 without changing the comparison, or infer units from the combined SDK sample.

There are12 new mapping rules for6 attributes, after the2 original health rules. No wildcard catch-all, hostPort/jmxUrl, RMI configuration, include/exclude filter or value conversion is added. No remote JMX is enabled.

## Installed evidence and confidence

Read-only inspection on December2 observed CSV `amqstreams.v3.2.1-10`, Kafka4.2.0 and JMX Exporter `1.5.0.redhat-00001` from its build-info metric. Running image digests are pinned in `evidence/installed-summary.json`. OCI labels identify operator image3.2.1 release12; the CSV suffix-10 and container release12 are different build identifiers and are preserved as observed, not treated as an upgrade instruction.

Broker config volumes mount each operator-generated per-broker ConfigMap at `/opt/kafka/custom-config/` without subPath. The owning Application remains pinned to5610bfa, automatic sync absent. No operator/broker image is changed by this package.

Source review uses Strimzi0.51.0 (the Streams3.2 upstream family), JMX Exporter1.5.0 and Kafka4.2.0. It establishes the expected propagation/reload path. Downstream bytecode was not compared, candidate Java regexes were not compiled/exercised and no actual reload was triggered. This is a source-reviewed configuration proposal, not a tested deployed integration.

## Rollout impact

**Expected mode: ConfigMap propagation and exporter reload, zero broker restarts.**

1. An authorized manual sync would update the one existing source ConfigMap.
2. The operator reads its YAML and updates `metrics-config.json` in the three existing per-broker ConfigMaps. Do not edit these generated ConfigMaps directly.
3. Kubelet projects those changes into the existing directory mounts. This is eventual propagation, not an instantaneous atomic change across brokers.
4. The exporter checks file modification time on scrape and reloads its configuration.

Strimzi0.51's broker configuration hash covers advertised addresses and unknown broker options, not metrics-config.json. Enabling/disabling metrics or changing pod/broker configuration is a different change and outside this proposal. Exporter1.5 source reloads changed files and retains the prior configuration on reload failure. These are source-derived expectations, not measured behavior of this vendor-patched build.

The shared ConfigMap reaches all three brokers: this is not an isolated canary. With the selected RF2/minISR2 and acks=all, an unexpected broker restart could block writes to affected partitions; these are also dual-role quorum members. No downtime is planned or approved by this rule-only proposal. No new Pod/PVC/CPU/RAM request, quota, topic, partition, retention, scrape interval, RBAC or network change is proposed. Added exporter/scrape CPU cost is unmeasured and is not claimed to be zero.

At most6 new samples per user per broker:4users x3brokers x6 = **72 additional quota series**. At the existing30s interval this is at most207,360 logical samples/day, or414,720 stored scrape samples/day if both selected Prometheus replicas scrape all targets. These are sample-count calculations, not physical disk/RAM guarantees. There is no client-ID cardinality expansion and no new recording/alert rules or external notifications.

## Later activation sequence: instructions only

No step below has been executed by this preparation.

1. Recheck the captured ConfigMap UID/content hash, image identities and owning Application. Confirm Kafka Ready, required ISR/quorum healthy, no concurrent operator/broker change, all held client Jobs still suspended/inactive. Preserve the16 historical terminal unsuspended Jobs without changing them merely to force a flag.
2. Complete the separately authorized offline candidate checks when allowed. The present task forbids tests, so parser/regex behavior against the real exporter is not claimed here.
3. Publish the reviewed rule-only edit to the **existing owning source file** `qualification/r3/r3-03/activation-execution/candidate/broker-scrape/metrics-configmap.yaml.disabled`, with PodMonitor byte-identical. Review the new full commit and pin the existing observability Application to it. Keep its source path, project/destination, no-auto-sync and FailOnSharedResource setting. Do not register a second owner or change the Kafka Application pin.
4. Only after explicit deployment authority, manually sync the named ConfigMap resource without prune. No workload or test authorization follows from a monitoring-only sync.
5. Observe operator reconciliation, the generated metrics keys, exporter reload success/failure/error self-metrics, existing health metrics and Prometheus scrape health on each broker. Keep broker Pod UIDs/restart counts/configuration hashes and all held Job states unchanged. Check actual sample freshness/identity when samples exist.
6. Use a proposed maximum10-minute read-only observation window for reconciliation, projection and scrapes. This is a local stop bound, not a vendor propagation promise. If convergence fails, stop and diagnose/revert under the approved window. Do not force a restart to satisfy the observation clock.

### Idle sensor caveat and later quota run

A loaded rule does not create an inactive Kafka quota sensor. Missing/NaN/expired values are not zero and cannot pass quota attribution. After monitoring-only activation, healthy reload plus preserved health/scrape is only **configuration activation**, not quota qualification.

The earlier disabled Stage0 document required missing typed metrics to stop data. This proposal does not silently arm or override it. The later run plan must explicitly distinguish bad/missing instrumentation from an idle sensor: if necessary, use its already budgeted positive/baseline traffic to instantiate sensors, require valid typed user/broker samples before the pressure phase, and stop on an instrumentation gap. This is a proposed orchestration clarification, not executed traffic or a higher budget. Keep the existing single-run <=300s and <=4,000,000 original-value-byte ceilings, reconcile every attempted outcome, and preserve the previous partial result. Do not invent a warm-up run outside that budget.

## Stop conditions

Stop any further activation or traffic on unexpected Pod replacement/restart, changed configuration hash, non-Ready Kafka, health-series loss, scrape/parse/reload failure, wrong entity labels, uncontrolled cardinality, resource pressure, changed held Job state or source ownership drift. A stale/absent sensor is INCONCLUSIVE, never PASS. An unexpected in-flight operator action is not guaranteed cancellable by stopping Argo sync.

There is **no approval** for fallback rolling restart, operator restart, changing quotas/requestPercentage, broader metrics export, disabling hostname checks, enabling remote JMX, data deletion, external notifications or a data test. Bring a concrete disruptive alternative back to the owner if it becomes necessary.

## Rollback

1. Keep all client Jobs held and stop any later approved data run through its existing stop contract. No data run is part of this package.
2. Restore the exact previous metrics.yml content from `rollback/metrics.yml.original` in the same owning Git source. Preserve the existing object name/namespace, ownership and PodMonitor. Publish and pin the reviewed rollback commit, then perform only the separately authorized manual ConfigMap sync, without prune.
3. Confirm the live source data hash matches `selection.disabled.json`'s original hash; allow operator reconciliation, directory projection and exporter reload. Confirm the two original health mappings and zero scrape errors. Quota series may remain queryable historically until staleness/retention; do not delete monitoring data.
4. Verify all broker UIDs/restart counts and held Job states against the pre-change record. Do not patch/delete generated ConfigMaps, Pods, PVCs or operator resources as routine rollback.
5. If the old configuration does not return cleanly or a restart seems necessary, stop and obtain explicit owner approval. Rollback also does not authorize a rolling restart or promise to cancel one already in flight.

## References and review limits

Exact URLs/content hashes are in `evidence/primary-sources.json`. Relevant primary sources: [Kafka4.2 monitoring](https://kafka.apache.org/42/operations/monitoring/), [Kafka4.2 JmxReporter](https://github.com/apache/kafka/blob/4.2.0/clients/src/main/java/org/apache/kafka/common/metrics/JmxReporter.java), [Strimzi0.51 KafkaReconciler](https://github.com/strimzi/strimzi-kafka-operator/blob/0.51.0/cluster-operator/src/main/java/io/strimzi/operator/cluster/operator/assembly/KafkaReconciler.java), [KafkaCluster](https://github.com/strimzi/strimzi-kafka-operator/blob/0.51.0/cluster-operator/src/main/java/io/strimzi/operator/cluster/model/KafkaCluster.java), [startup agent path](https://github.com/strimzi/strimzi-kafka-operator/blob/0.51.0/docker-images/kafka-based/kafka/scripts/kafka_run.sh), [JMX Exporter1.5 collector](https://github.com/prometheus/jmx_exporter/blob/1.5.0/collector/src/main/java/io/prometheus/jmx/JmxCollector.java).

Executed: read-only metadata/self-metric reads, source and OCI-config inspection, local YAML/JSON document generation and static field/hash/diff checks. Not executed: unit/regression/regex fixture tests, compilation, broker/client/producer/consumer tests, server dry-run, deployment/sync, reload or image build. No commit/push for this preparation. Existing R3 evidence and unrelated worktree changes remain unchanged.
