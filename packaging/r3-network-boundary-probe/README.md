> December1 execution overlay: the first NET-K sequence passed for its scoped ordinary-namespace/broker path, with actual permitted/forbidden/permitted observations and installed ingress-drop corroboration. The NET-H first control was stopped by a collector API-default error, canonical result unrecovered; NET-H remains inconclusive and was not restarted. Frozen observe.py/lock and v1 source defaults remain unchanged. See [NET-K result](../../docs/r3-net-k-result-2026-12-01.md), [NET-H inconclusive result](../../docs/r3-net-h-inconclusive-result-2026-12-01.md) and the [disabled revised NET-H packet](../r3-net-h-v2/README.md).
>
> Pure collector fixes passed7new metadata/OVSDB regressions and3separate stage-hint regressions; neither prior completed set nor the15observer suite was repeated. The7case helper body used during NET-K phases is retained by exact pre-recorded hash; the later full helper adds unique abbreviated-hint mapping. Read-only trace options were corrected for two independent conntrack zones and installed CLI argument form; initial unsuitable trace output is retained/excluded, actual TCP controls were not rerun. Later actual source/header/driver versions and sanitized receipts are sealed separately. No timeout-alone PASS or hostile Kubernetes tenant claim.

# Kafka and evidence-sink network observation candidates

**15new stubbed-socket observer checks passed once; all six observation Jobs remain disabled and suspended. No actual network observation or sandbox source was executed.** The two existing qualification rows each have permitted-before, forbidden, permitted-after observations. A failed TCP connect is never an isolation PASS.

Each observation performs exactly one application-level connect attempt to a fresh Ready Pod's numeric private IPv4, closes the socket and sends zero application bytes. There is no TLS, HTTP, Kafka or Kubernetes client, credential mount, host networking or retry. Kernel SYN retransmission is not measured and is not equated with application attempt count. New Pod requests25mCPU/32Mi, limits100m/64Mi; connect timeout5seconds, client12seconds, outer timeout15seconds, Job30seconds, backoff0. Existing runner image is reused; no PVC/operator/broker rollout.

| Case | Permitted source | Forbidden source | Target |
|---|---|---|---|
| NET-K | Ordinary Pod in kaas-demo | Proposed ordinary Pod in new kaas-r3-negative-peer namespace | Same pinned Ready broker9093 |
| NET-H | New ordinary Pod in kaas-demo with evidence-owner label | New ordinary Pod in kaas-demo with neither client nor evidence-owner label | Same pinned Ready sink8443 |

The saved Kafka policy admits all Pods in kaas-demo/kaas-kafka on9093; an unlabelled same-namespace Pod cannot be a Kafka negative. Sink admission is label-based within kaas-demo. Never relabel existing Pods, modify current policies or infer hostile tenant isolation from labels an authorized Pod creator could copy.

`disabled/proposed-namespace-and-image-pull.yaml.disabled` proposes the separate NET-K negative namespace and a get-only, single-imagestream pull Role/Binding for its one source SA. Nothing is created or registered. Future readiness must verify that exact image authorization and usable ordinary SCC allocation; do not assume cached images bypass authorization. Network Pods omit historical fsGroup values so a new namespace's restricted SCC can assign its actual range. No Secret or broad image-puller grant is proposed.

## Evidence join required

`OBSERVATION_COMPLETE_NOT_QUALIFICATION` with exit0 means only that the bounded observation completed. A negative CONNECTED result is FAIL and stops the batch. A positive failure, local permission error, unreachable route or unknown error is inconclusive. Timeout/refused negative outcomes alone remain unqualified.

Before any future run, save target/source Pod/namespace UID/labels, Service/EndpointSlice/current readiness, CNI version/path and **all** policies selecting either peer. The proposed source policy explicitly allows the exact target port/selector; refresh additive policy unions and exclude any source-egress or route confound. Both permitted controls must reach the same destination. To close the ingress claim, attach applicable actual dataplane/policy-enforcement corroboration for the forbidden source and destination; do not turn a proposed boolean or manually filled witness into runtime evidence. If that corroboration is unavailable, retain the result as inconclusive.

An observer must compare source Pod UID from downward API with actual Pod evidence, verify all three target bindings agree before/after and match results/profile/source/image/normal timely exit. Profiles have no target pin/window/source commit/approval by default. Neither namespace, image-pull grant nor any probe is deployed or GitOps-referenced. Preserve deletion-disabled configuration, all four existing client Jobs suspended, historical probes and seven-day custody/second copy.
