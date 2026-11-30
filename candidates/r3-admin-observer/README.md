# Disconnected read-only ADMIN observer candidate

This one KafkaUser is a candidate resource, not deployed or referenced by existing Kustomize/ArgoCD applications. Publish/pin it for a separate narrowly scoped manual GitOps registration only after applicable readiness and current operation authority. No broker/topic/tenant ACL change, data access, image/PVC/operator or workload is introduced by this source publication.

The subject `kaas-r3-config-observer` is fixed by the already checked f34b9b5 ADMIN source. Its only permissions are literal `kaas-sbx-a-events` Describe and DescribeConfigs. The latter ACL permits that topic's configuration descriptions generally; it is not a per-key ACL. The client itself requests only `retention.ms` and does not export its value. No Read, Write, wildcard, consumer-group, cluster or mutation permission is granted.

Do not apply this resource directly: Kafka changes remain GitOps-driven. The currently disconnected resource is inert until an authorized registration/manual sync. Keep automatic sync/prune/deletion disabled. The operator-generated credential stays in kaas-kafka until a separately controlled, create-only memory delivery prepares the existing ADMIN candidate. No credential value/hash is in this repository. No account creation, delivery or ADMIN test occurred in this preparation.
