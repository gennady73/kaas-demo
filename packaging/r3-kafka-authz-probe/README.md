# Kafka metadata and read-only administration candidates

**Java compilation passed;15new protocol cases and12new supervisor cases passed on their first run. Deployment stays disabled; no sandbox case has run.** These candidates fill the existing META/ADMIN capability gaps without Produce, Fetch, topic creation, configuration mutation or a new runner image.

`KafkaAuthorizationProbe.java` retains the previously reviewed raw bounded protocol/SCRAM mechanisms from the AUTH source. It uses the pinned Kafka SDK4.2.1.redhat-00003, exact source-lock and existing image41f328c8. TLS verifies the bootstrap DNS identity while TCP targets one fresh Ready numeric backend; no Service/DNS fallback. Response correlation, exact requested resource/name/type, bounded frames, server SCRAM proof, iteration limits and typed errors precede classification. No raw errors/config values/passwords are exported. Credentials use an anonymous stdin pipe, never arguments/environment.

| Candidate | Controls / negative | Bound |
|---|---|---|
| META | Tenant A own-topic Describe before/after; explicit tenant B topic Describe negative with auto-creation false |3cold processes,12RPC start attempts maximum; zero values |
| ADMIN | Proposed read-only observer DescribeConfigs before/after; tenant A own-topic metadata then DescribeConfigs negative |3cold processes,13RPC start attempts maximum; zero values |

Own topic is `kaas-sbx-a-events`, foreign topic is `kaas-sbx-b-events`, tenant credential is the existing `kaas-sbx-a-producer`. The only requested configuration key is `retention.ms`. Configuration response values are parsed only to establish a real successful owner control and are never included in result evidence. ADMIN requests **DescribeConfigs v1**, the pinned SDK's lowest supported version; unsupported version/request errors cannot pass as authorization denial. Each case has a90second client/20second phase/120second Job limit and no retry/backoff. One new Pod, requests100mCPU/256Mi and limits500m/512Mi, no PVC.

## ADMIN positive control remains a proposal

No suitable existing privileged observer credential was assumed. `disabled/proposed-observer-user.yaml.disabled` proposes `kaas-r3-config-observer` with only literal own-topic Describe and DescribeConfigs. It has no Read, Write, wildcard, group, cluster or mutating Admin ACL. The observer has not been created, synced or delivered. This isolated optional manifest is not part of either Job resource bundle and is not connected to GitOps.

A future ADMIN run needs accepted observer provisioning, Ready/ownership/ACL checks and controlled memory-only delivery into the test namespace. The supervisor refuses ADMIN unless `observer_provisioned_and_approved` is true. META does not mount or depend on this observer and can advance independently. Do not weaken tenant ACLs or reuse operator/superuser credentials just to get a positive control.

## Required before execution

The new correlated-protocol/false-positive/redaction/containment checks passed once; use their exact source fingerprints rather than repeating the completed suites. These local fixtures do not prove broker authorization or deployed admission. Publish exact reviewed source if later selected; refresh backend binding before/after, real CA hash, existing credential bindings, own/foreign Topic readiness/existence and collision-free names. Expected foreign success is FAIL, unsupported/unknown/timeout/wrong resource is INCONCLUSIVE, and missing controls cannot pass. All new Jobs remain suspended, existing four R2 and historical probe Jobs are untouched, source arming fields unset. No Kafka topic value data, Secret read, cluster access or runtime probe occurred during preparation.
