# Metadata and read-only administration preparation

The existing META and ADMIN gaps now have disabled candidates in [the source package](../packaging/r3-kafka-authz-probe/README.md). No Kafka topic values, existing Job changes, broker/tenant ACL changes or deployments occurred during this preparation.

The first new loopback protocol run passed15cases; the first new supervisor run passed12cases. These are27new cases, not repeats of completed AUTH/KCA/KHOST suites and not27live Kafka tests. Tests cover exact resource names/types/correlation, explicit typed denial, wrong-layer/unsolicited-success rejection, fresh binding/window gates, per-phase credential choice, stderr redaction and process deadline handling. The existing raw-protocol fixture mechanics were reused, without invoking the earlier AUTH test methods. Temporary synthetic keys stayed under/tmp and were cleaned; no private keys are packaged.

Cached Red Hat JDK21.0.12 compiles source with `--release17 -proc:none -Xlint:all`; the pinned Kafka SDK is4.2.1.redhat-00003. SDKinspection shows DescribeConfigs v1 is the lowest supported schema. Only literal-topic `retention.ms` may be described, and configuration values are never exported. The current runner image is reused; no new image build.

META can proceed independently with existing tenant A credentials and known Ready own/foreign topics, fresh binding/readiness, a published exact source commit and one bounded metadata-only attempt. ADMIN stays disabled until its proposed read-only observer exists with accepted exact ACLs and credential delivery. No operator/superuser credential is substituted. The optional new KafkaUser is a disconnected proposal; no provisioning is implied by this publication.

Neither compilation nor loopback fixtures close either runtime security row. Both profiles keep deployment/execution/deletion/notifications disabled, unset authority/window/commit/binding, and suspended new Jobs. Source and test hashes are in `evidence/first-validation.json`; full logs are sanitized first-run receipts. No independent C6/C3 review or production qualification is claimed.
