# R3-05 monitoring-only activation — December 2, 2026

**Monitoring activation passed. R3-05 quota/fairness qualification remains partial.** The approved package at `0318e3e54f70b72c3958d80c9ed5e6fe7dd71d10` was activated through the existing `openshift-gitops/kaas-demo-observability` Application. Its source is now `575a90f8da7be22b696b335d186c4d60ce8fd6a1` plus the package's ConfigMap-only inline Kustomize patch; the repository and source path are unchanged. Argo CD is Synced/Healthy.

## Verified outcome

- Only `ConfigMap/kaas-kafka/kaas-dev-r3-jmx-metrics` was manually synced, with no prune, force or automated sync. Argo's installed renderer compared the complete source successfully: ConfigMap OutOfSync and unchanged PodMonitor Synced before execution.
- The source content has corrected-rule SHA256 `aaa220b84f530474d3664b2181b39d60277c7b67da35c051c97b0d76874e8cc7`. All three operator-generated `metrics-config.json` files match its parsed rules.
- Installed JMX Exporter `1.5.0.redhat-00001` reloaded on all three brokers: success counters rose from0 to1; failure counters and scrape errors stayed0. Propagation, reload and final verification completed within the prepared10-minute bound; final checks were about188 seconds after the accepted sync request.
- All three broker Pod UIDs, annotations/configuration hashes, images and restart counts were preserved. Kafka remained Ready; its spec and generation were unchanged. No restart or rollout was required.
- Final Prometheus queries show three fresh healthy scrape targets and all15 original health samples: no under-replicated/under-minISR/offline partitions or replicas, and exactly one active controller. No quota sensor samples were present while clients were idle. Absence is not zero and does not qualify quota attribution.
- All48 Job identity/version/suspension/active snapshots were preserved, including32 held Jobs and the four original suspended clients. Zero Jobs were active. Historical terminal Jobs were not modified.

No producer/consumer tests, Kafka topic data, deletion, prune, external notification, resource-budget increase, ACL/topic/quota change or new workload occurred. The session used verified TLS and the supplied token only in memory, then closed. The immutable preparation files still contain disabled gates; they are historical inputs, not an assertion that the live monitoring activation did not occur.

## Readiness and bounded execution details

Before changing source, checks confirmed the exact owner UID/spec and source ConfigMap UID/original content hash, Kafka generation-current Ready, three Ready brokers with the previously observed images, healthy direct exporter health samples and idle preserved Jobs. The PodMonitor comparison initially differed only by API-added `action: replace`; the installed PodMonitor CRD explicitly defaults that field. After applying that documented default for comparison, specs matched. This was not a live PodMonitor edit.

Two sync-operation JSON Patch submissions were rejected with HTTP422 before any operation was accepted. A dry-run diagnosis isolated rejection to the nested `/spec` test; UID-only and operation-only dry-runs passed. The exact server/library cause remains unknown. A third submission checked the entire spec locally against the published forward manifest and guarded that exact snapshot atomically with UID and fresh resourceVersion tests. It was accepted and executed once. No force or broader sync was used; the operation has retry limit0. The earlier suggestion that resourceVersion drift caused the rejection was not established and is superseded by this diagnosis.

An immediate post-sync read still showed the old two-rule generated configuration; subsequent reads showed all14 rules on all brokers, followed by successful file reload. This was eventual operator/projection propagation within the observation bound, not a test failure or claimed outage. Intermediate stage-error/diagnostic evidence is retained alongside the final result.

## Evidence and rollback

Sanitized execution records are under [monitoring-activation-2026-12-02](../qualification/r3/r3-05/monitoring-activation-2026-12-02/): `result.json`, before/after source and generated ConfigMaps, Application comparison/operation/readback, broker metrics, Prometheus responses, Job preservation, request audit and memory-session closeout. `observer-scripts/` records executed local orchestration without credentials. `sha256.json` seals the exported evidence; a second copy resides in the shared project review directory.

Rollback remains the published original source at `5610bfa484b13599e3218b1bcdb366769deba13d` without the inline patch, followed by a scoped manual ConfigMap sync without prune. Never edit generated broker files or restart brokers to force convergence. If the package's nested spec JSON test encounters the same API limitation, stop before mutation and use reviewed exact local-spec comparison plus atomic UID/resourceVersion guards; do not issue an unguarded replacement. Rollback was prepared but not needed or executed.

The next R3-05 step is the separately bounded quota/fairness follow-up: establish valid typed user/broker sensor samples within its existing traffic/runtime budget, then distinguish byte-quota pressure from request-quota throttling and reconcile delivery. This activation did not authorize or execute that run. The activation stage did not commit or push these results; this report and the sealed evidence are now prepared for publication.
