# R3-02 HTTP wrong-CA result — December 1, 2026

**PASS_SCOPED_HCA.** The single authorized HCA probe from `d7ba0cb20220e3f9f7f8570e34a2b3725291f77b` ran once with no retry. Client runtime **497 ms**; external observation **7.444 seconds**. No Kafka requests, topic values, credentials or Authorization headers were used.

| Phase | Result | HTTP status | k6 error code |
|---|---|---|---|
| positive_before | HTTP_TLS_OK | 404 | 1404 |
| negative | X509_UNKNOWN_AUTHORITY | 0 | 1310 |
| positive_after | HTTP_TLS_OK | 404 | 1404 |

The two valid controls reported TLS1.3 and the pinned backend IP `10.128.2.31`. The wrong-CA result reported status0/error1310 (`X509_UNKNOWN_AUTHORITY`); k6 exposes no negative peer certificate/IP here. This is a typed rejection with same-backend positive controls, **not a same-leaf packet capture claim**. No trust bypass, redirect or DNS/Service fallback was allowed. HHOST was not started.

## Source, readiness and runtime

The exact published run plan/bundles and both package manifests were checked at d7ba0cb; runtime JS, Python supervisor, lock and unrelated CA were byte-identical to `5905484708f8e2bef22cb7754dd129e85eda4d0c`. The prior selected two-case offline validation was reused; no behavioral suite was repeated.

Memory-only API access authenticated as admin with verified API CA. Ten pre-existing Jobs were freshly observed suspended/active0. The sink had one Ready Pod, matching Service/Ready EndpointSlice and current-generation available Deployment. Backend `kaas-r2-evidence-68fbdb6467-dkjbh` was bound by private IPv4, PodUID and ServiceUID; this binding was rechecked before registration, immediately before start and after the probe.

Readiness made no HTTP requests. A read-only sink exec obtained **only its public serving certificate and source hashes**. Local OpenSSL verification checked the serving certificate against the injected public service CA and `kaas-r2-evidence.kaas-demo.svc` hostname. Its server/store/export source hashes matched the reviewed source. No Kubernetes Secret API, private key or sink token was read. Source inspection confirms the fixed unknown GET path returns404 before credential/store dispatch.

The complete current namespace NetworkPolicy set, namespace labels and source/sink Pod labels were captured. Existing sink ingress permits the owner-labelled probe; no existing policy selects the probe for broader egress. Only the new probe's8443 sink-only egress policy was added. This documents the current trusted-owner scope; it does not prove hostile same-namespace admission isolation. Existing policies' UIDs/resourceVersions/specs were unchanged afterward.

Namespace fsGroup allocation and absent quota/LimitRange constraints were checked. A request-based scheduling-headroom estimate found eligible Ready node capacity for100mCPU/256Mi. It is not throughput/current-usage proof and excludes native sidecar-init accounting; actual scheduling then succeeded. Limits500mCPU/512Mi, no PVC, new image or Secret mount; service-account token disabled. The installed sink image/source/configuration and its CA/public certificate remained unchanged.

Job `kaas-r3-hca-v1-r1`, Pod `kaas-r3-hca-v1-r1-x28wz`, used the existing image:

```
image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a
```

Observed SCC `restricted-v2`; Pod Succeeded, exit0/Completed, zero restarts. The supervisor checks the native k6 binary hash0174513d51947fb65aa17ae70f85fea19f7ed5a605aae0ca6d016d8e1cd94cc0. Result stdout and termination JSON agreed with the authorized profile and source lock `7939b05c48a9fb90226be4b0df14b894d6dfd6fc709bdc587d7e40636ac9f0bc`. The supervisor's ephemeral result file was not independently read after exit.

## Accounting and preservation

Exactly three cold k6 HTTP client invocations were accounted: valid / one wrong-CA / valid. The fixed path was `/__kaas_r3_tls_probe__`, with no event/stop/seal/export call, POST or auth header. These are source/client observations; no sink access log or wire capture independently counted requests. The negative produced a TLS trust error before a successful HTTP response. Zero Kafka requests and topic value bytes were reported.

The new Job reached terminal completion, then was suspended. All **eleven** Jobs were finally suspended/active0; original ten UIDs and resourceVersions were unchanged, including all four R2 client Jobs. The sink stayed Ready with unchanged Deployment spec/generation, binding, source, CA and public certificate. No existing Kafka/GitOps/tenant configuration or Registry API was accessed/changed. Deletion and external notifications remained disabled; no automatic follow-on is armed. Only new scoped SA, immutable source/profile ConfigMap, egress policy and probe Job were created.

## Evidence and remaining scope

[Sealed capsule](../qualification/r3/r3-02/hca-run-2026-12-01/) contains readiness/public trust and source evidence, policy/scheduler review, exact executed observer envelope, authorized profile, one-start and poll records, safe results, terminal/suspended observations and preservation receipts. SHA256 manifests and a byte-identical shared-workspace copy at `docs/reviews/r3-hca-v1-r1-2026-12-01/` are checked in `docs/reviews/r3-hca-validation-2026-12-01.json`. Raw termination-message trailing whitespace is retained as exported. The credential-session memfd was closed after its final read-only Job checks; no bearer was stored in evidence.

Retain through at least **2026-12-08T08:30:37.730316+00:00**; no TTL/delete or cleanup was configured. This custody instruction does not prove future infrastructure storage survival. Results, sanitized evidence and documentation are included in the owning HTTP wrong-CA publication commit. Publication does not repeat the probe or change cluster resources.

HCA is closed for this bounded actual-k6 wrong-trust case. **Six runtime area items remain:** HHOST, NET-K, NET-H, SECRET, payload limits and quotas. No broad TLS, tenant-isolation, no-loss, continuity/capacity, recovery or release acceptance is implied.

A [portable pre-publication artifact validation receipt](../qualification/r3/r3-02/hca-artifact-validation-2026-12-01.json) records the preservation and fingerprint checks.
