# R3-02 HTTP hostname-mismatch result — December 1, 2026

**PASS_SCOPED_HHOST.** One bounded HHOST probe from `d7ba0cb20220e3f9f7f8570e34a2b3725291f77b` ran once with no retry. Client runtime **411 ms**; external observation **7.46 seconds**. The probe used no credentials/Authorization headers and sent no Kafka request or topic value.

| Phase | Observed outcome | HTTP status | k6 code |
|---|---|---|---|
| positive_before | HTTP_TLS_OK | 404 | 1404 |
| negative | X509_HOSTNAME_MISMATCH | 0 | 1311 |
| positive_after | HTTP_TLS_OK | 404 | 1404 |

The valid controls used `kaas-r2-evidence.kaas-demo.svc`; the negative used `kaas-r3-sink-name-mismatch.invalid`. Both names were fixed to the same private backend `10.128.2.31`. The real service CA was selected for all HHOST phases, with no trust bypass, redirects or DNS/Service fallback. Successful controls reported TLS1.3 and the pinned peer; the negative reported a typed hostname error1311. **Go verifies the hostname before chain construction**, so this negative alone does not establish chain acceptance. Correct-name/CA controls establish applicable trust viability; k6 exposes no negative peer certificate/IP here, and no same-leaf or packet-capture claim is made.

## Readiness and execution evidence

The d7ba0cb package/bundles and35package fingerprints were verified, and runtime source remained exactly `5905484708f8e2bef22cb7754dd129e85eda4d0c`. Previous two-case offline validation and the prior live HCA result were reused; neither was rerun. Memory-only API access authenticated as admin with verified CA; all eleven pre-existing Jobs were suspended/active0.

The sink had one Ready Pod, available/current Deployment, matching Service and Ready EndpointSlice with fresh numeric-IP/PodUID/ServiceUID binding. A read-only sink exec obtained only its public serving certificate/source hashes. Local OpenSSL checked issuer/trust, validity and correct DNS name using the injected service CA. There was no HTTP readiness request, Kubernetes Secret API/private-key/sink-token read, credential delivery, or configuration change. The fixed unknown GET path returns404 before auth/store dispatch in the unchanged inspected sink source.

The current full namespace policy union and source/sink/namespace labels were captured: existing sink ingress permits the owner-labelled probe, no existing broader egress policy selects it, and only its new8443sink egress policy was added. Namespace group allocation, absent quota/LimitRange restrictions and request-based node headroom were checked. The headroom estimate excludes current utilization and native sidecar init accounting; successful scheduling is independently observed. Policy scope remains trusted-owner, not hostile same-namespace admission qualification.

Job `kaas-r3-hhost-v1-r1`, Pod `kaas-r3-hhost-v1-r1-6ctrj`, completed under `restricted-v2` with exit0/Completed and zero restarts. It used the existing image:

```
image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a
```

The runtime supervisor checks binary SHA2560174513d51947fb65aa17ae70f85fea19f7ed5a605aae0ca6d016d8e1cd94cc0. Source-lock `7939b05c48a9fb90226be4b0df14b894d6dfd6fc709bdc587d7e40636ac9f0bc`, authorized profile and canonical stdout/termination JSON agreed. The supervisor's ephemeral result file was not independently read after exit.

Bounds stayed20second phases/90second client/120second Job/150second external observer, one Pod, three cold k6 processes, one negative invocation, no retry. Requests100mCPU/256Mi, limits500mCPU/512Mi, no new image/PVC/Secret mount or service-account token. Source/client evidence accounts three credential-free HTTP client invocations to `/__kaas_r3_tls_probe__`; no POST/event/stop/seal/export endpoint or Kafka API. No access-log or wire capture independently counted requests.

## Closeout and custody

The new Job reached terminal completion and was suspended. All **twelve** Jobs were suspended/active0 at close; the original eleven exact UIDs/resourceVersions were unchanged, including all four R2 client Jobs and the prior HCA Job. The sink remained Ready; its Deployment spec/generation, source, binding, CA and public certificate were unchanged. Existing NetworkPolicy specs/resourceVersions were preserved. Only four new scoped probe resources were created. No Kafka/GitOps/tenant configuration or Registry API was accessed/changed; deletion and external notifications stayed disabled. No other case was started and no automatic follow-on is armed.

[Sealed capsule](../qualification/r3/r3-02/hhost-run-2026-12-01/) contains exact observer scripts, readiness/public-source/trust/policy/resource evidence, authorized profile, one-start/polls, results and terminal/suspended preservation receipts. A SHA256 manifest and byte-identical shared-workspace copy at `docs/reviews/r3-hhost-v1-r1-2026-12-01/` are verified by `docs/reviews/r3-hhost-validation-2026-12-01.json`. Raw termination-message trailing whitespace is preserved. Memory-only session/descriptor closed after final Job checks; no credential was exported.

Retain through at least **2026-12-08T08:42:11.563496+00:00**. No TTL/delete/cleanup was configured; future seven-day storage survival is a custody obligation, not a tested guarantee. Results, sanitized evidence and documentation are included in the owning hostname-mismatch publication commit; publication repeats no test and makes no cluster changes.

HHOST is closed for the bounded actual-k6 hostname case. **Five runtime area items remain:** NET-K, NET-H, SECRET, payload limits and quotas. Broader recovery, continuity/capacity and release acceptance remain open.

The [portable pre-publication artifact validation receipt](../qualification/r3/r3-02/hhost-artifact-validation-2026-12-01.json) records source, preservation and fingerprint checks.
