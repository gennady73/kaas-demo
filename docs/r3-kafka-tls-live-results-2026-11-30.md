# Kafka CA and hostname qualification results

**Both scoped TLS boundaries passed from `ca940ed14ae2b9c2249cbfef09fe9ff7276ae191`.** One corrected wrong-CA attempt and one independent hostname-mismatch attempt completed; neither was retried. This reduces the previously listed eleven security/payload/quota acceptance items to **nine**. R3 as a whole remains incomplete.

| Case | Observed sequence | Client duration | Result |
|---|---|---|---|
| KCA | Correct CA succeeds → typed PKIX chain rejection → correct CA succeeds | 19.686s | PASS_SCOPED_KCA |
| KHOST | Correct name succeeds → typed endpoint-name rejection after valid chain → correct name succeeds | 19.587s | PASS_SCOPED_KHOST |

Each attempt used three cold TLS connections, one negative connection, a90second client limit and120second Job deadline, no automatic retry, one new restricted-v2 Pod and the existing digest-pinned Java21 image. The published package sources/locks were byte-checked against ca940ed before activation. No image build or broker rollout was needed. All phase peer IPs are `10.131.0.19`, broker `kaas-dev-dual-role-0` UID `256b20a4-c4a8-4858-b787-760e8074ea96`; each attempt had a fresh fixed binding and before/after EndpointSlice/Ready-Pod match. Both runs retained leaf `6dbba28f67b73a3450e135f90259e77799b32263ba35e51e4c61a7db38a5d9e1`. Normal exit0, successful Pod, matching stdout/termination JSON, source-lock/profile/image identity and broker Ready/unchanged generation were observed.

R3-TLS-LIVE-01 is resolved for these corrected fixed-backend attempts. The earlier [inconclusive attempt](r3-kca-run-result-2026-11-30.md) remains unchanged and nonpassing. This result does not retrospectively establish its backend attribution or underlying negative error. TLS does not attest Kubernetes UIDs; the observer verifies the binding separately.

## Independent progress

[Service-account authority reviews](../qualification/r3/r3-02/secret-authority-refresh-2026-11-30/result.json) returned ten denials for sensitive Secret/workload/exec/RBAC/token actions and three positive authorization controls. These are effective access reviews for the tokenless probe SA only; no forbidden resource operation, Secret read or token issuance occurred. The full tenant Secret/admission boundary remains open, because the tenant principal and workload contract are not selected. No claim of hostile tenant isolation or independent reviewer concurrence.

## Remaining finite list

| ID | Area | Next concrete work or constraint |
|---|---|---|
| R3-02-HCA | Evidence HTTP CA | Needs reviewed sink TLS-stack probe; Kafka Java trust result does not qualify the Python evidence client. |
| R3-02-HHOST | Evidence HTTP hostname | Can share the HCA preparation and endpoint observations; retain separate negative result. |
| R3-02-META | Foreign-topic metadata | Needs exact known foreign/own-topic Describe pair and typed denial; no record fetch or auto-creation. |
| R3-02-ADMIN | Read-only administration | Needs exact DescribeConfigs denial and approved owner success projection; no mutating Admin request. |
| R3-02-NET-K | Forbidden Kafka namespace peer | Needs ordinary source outside allowed namespaces and same-destination positive control, no source-egress confound and intended-layer policy corroboration. |
| R3-02-NET-H | Forbidden sink Pod peer | Needs ordinary unlabelled source and labelled positive control; no relabelling current Pods/policy changes, and no HTTP bearer. |
| R3-02-SECRET | Tenant Secret/workload authority | Scoped probe-SA reviews advanced; tenant principal/workload/admission model not yet selected. |
| R3-04 | Current tenant payload limits | Deferred under zero-topic-data constraint; historical2MiB smoke does not qualify current tenant release. |
| R3-05 | Quota and fairness | Deferred under zero-topic-data constraint; configured quotas are not measured throttling/fairness. |

The smallest independent implementation batch is the two sink trust/name checks, with separate outcomes and the existing sink service CA/client TLS stack. Metadata/admin and connection-only network probe preparation can proceed independently; they need narrow reviewed capabilities beyond the Kafka TLS package, not another Kafka CA retry. Payload/quota runs require relaxing the current no-topic-data restriction. No additional decision is needed for the completed work; the tenant authority choice is needed only before claiming the full SECRET boundary. Recovery/continuity, operational signals and final release remain separate existing R3 obligations outside this nine-item count.

## State, custody and limits

All four original client Jobs remain suspended/active0 with unchanged UID/resourceVersion. Historical AUTH/failedKCA Jobs remain unchanged and suspended. Both new completed probe Jobs `kaas-r3-kca-v2-r1` and `kaas-r3-khost-v2-r1` are suspended/active0; final receipt covers all eight Jobs. No producer/consumer test, Kafka protocol request or topic value data was sent. No existing ACL, credentials, broker configuration, Registry deletion policy or external notification configuration changed. Prior same-day disabled Registry flags are referenced; no new Registry API query was made.

Sanitized capsules: [KCA](../qualification/r3/r3-02/kca-fixed-run-2026-11-30/README.md), [KHOST](../qualification/r3/r3-02/khost-run-2026-11-30/README.md), [authority reviews](../qualification/r3/r3-02/secret-authority-refresh-2026-11-30/README.md). At least seven days of custody, completed sandbox Job/Pod retention without automatic cleanup and hash-verified exported second copies under the shared workspace `docs/reviews/` apply. The source package stays disabled; armed manifests/profiles are expired historical evidence and must not be replayed. The memory-only credential session is closed. Raw protocol wire captures and the ephemeral result file were not independently collected; counts reflect reviewed source plus matching phase results. Only the selected broker, names, trust paths and observed image/version are qualified.

The initial execution task produced local results without publication. The later user request authorizes publication of these results and their sealed evidence; publication is verified in the coordinator receipt after push.
