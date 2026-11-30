# R3-02-KHOST completed single attempt

**PASS_SCOPED_KHOST** from published source `ca940ed14ae2b9c2249cbfef09fe9ff7276ae191`. User authority is recorded in `authorized-run-record.json`; the finite window has expired. One new Job, one Pod, no automatic retry. The new Job is now suspended. Armed profile/manifests are historical evidence, not reusable deployment configuration.

Client elapsed 19.587s; three TLS connections, zero Kafka protocol requests, zero value bytes and no credential mounts. Valid controls and intended-layer rejection are in `probe-result.json`; stdout and Kubernetes termination JSON match. A reviewed ephemeral file is written by the supervisor but was not separately read after exit.

Selected broker IP/PodUID/ServiceUID matched fresh EndpointSlice/Ready Pod observations before start and after termination. All three exported peer IPs and certificate fingerprints agree. Bootstrap DNS remains the verification identity except for the deliberate hostname-negative phase. No CA bypass, source/image drift or backend fallback was used.

`protected-jobs-before/after.json` prove the protected Jobs unchanged. The original four R2 Jobs stay suspended/active0, as do historical AUTH and failed KCA Jobs. Registry deletion and external notifications were not changed or exercised; prior same-day disabled deletion-policy evidence is reused without a fresh Registry query. No broker/topic/ACL/credential changes.

`custody.json` specifies at least seven-day retention, no automatic cleanup and a hash-verified second copy in the shared workspace. `artifact-manifest.json` seals all other files. Observer scripts are historical stage sources only. No independent reviewer or production/service-wide acceptance is claimed.
