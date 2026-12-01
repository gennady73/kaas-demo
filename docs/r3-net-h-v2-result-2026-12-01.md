# NET-H v2 sink network boundary — December 1, 2026

**PASS_SCOPED_NET_H.** The one authorized revised sequence from published package `fb957648dafdb0cb7b93b32507afa81fe11ec2a8` completed with paired permitted controls and an enforced forbidden-source denial. Three application-level TCP connect attempts total, one per phase; no automatic retries, application writes, Kafka protocol/HTTP requests, topic values, credential mounts or external notifications. Kernel SYN retransmissions are not counted as application attempts.

| Phase | Actual TCP result | Client milliseconds |
|---|---|---|
| positive_before | CONNECTED | 3 |
| negative | TIMEOUT | 5096 |
| positive_after | CONNECTED | 3 |

First phase start to final Job completion: **80.236 seconds**, within the 240-second sequence budget. Same Ready sink `kaas-r2-evidence-68fbdb6467-dkjbh`, IP `10.128.2.31`, port 8443, Pod UID `db320382-cda8-4a4b-8ea0-957e75cb9ec6` and Service UID throughout. Sources used its worker, ordinary restricted-v2 Pods, 25m CPU/32Mi requests and 100m CPU/64Mi limits; one active Pod maximum, no new PVC/image/namespace/RBAC. Each phase retained 5-second connect, 12-second observer, 15-second outer and 30-second Job bounds. The published 8-second post-observation hold stayed within those caps to retain interfaces for read-only trace capture.

## Enforcement evidence

Both owner-labelled controls connected; the negative source carried neither owner nor R2-client labels. Complete source/target labels, source egress policy union and sink ingress union were reviewed; no additional selecting source egress policy confounded the proposed allow. Source IP/MAC/logical-port/ofport and target binding were saved per phase.

The negative's installed source egress allow admitted TCP 8443, the trace selected the exact sink outport, and the target namespace default-deny ingress ACL dropped it. SB logical flow `83530022-395e-4cce-ab49-075388180b41` uniquely maps through its stage hint to NB default-deny ACL `aba93076-e7c2-46dd-9c17-33baf07e94ce`. Source allow maps to its actual new negative-source policy by the exact full NB ACL predicate in the captured OVN trace and matching physical-flow cookie. The later source SB-row query returned no row after source networking completed; that failed read and original collector version are preserved. No full source SB UUID/stage-hint relationship is claimed from that unavailable row, and no connection was repeated. The independent destination SB-to-NB stage-hint mapping remained available and was required. Physical OpenFlow replay ended `Datapath actions: drop`; final permitted replay output to the sink's installed ofport 21, consistent with the actual connected control. Timeout alone was not promoted to PASS.

OVN/OVS replay used representative source TCP port 45000, actual captured Pod network identities and two explicit new conntrack zones. No packet or `--generate` argument was supplied. This is installed-rule corroboration, not packet capture, actual ephemeral-port observation, wire-count measurement or attribution of aggregate flow counters. The same version-specific primary documentation and corrected CLI forms recorded in the published NET-K review were reused; no separate compatibility claim or repeated unit suite.

## Collector correction and source identity

Published v2 packet and all fingerprints were verified before registration. The frozen TCP observer/source-lock remains at4086809; runtime profile source-resource pin records the owning packagefb95764. Actual stdout/termination agree; imageID, PodUID/downwardUID, namespace, SCC, profile/source hashes and zero restarts/normal exit checked per phase. The corrected API-default/OVSDB/stage-hint guard was reused, with its previously recorded ten passing regressions; no offline suite was rerun.

The exact18named-Job UID/resourceVersion/suspension/active guard was batched into two namespace-scoped read-only lists to bound API latency, retaining all fields and original Job scope. This collector-only optimization changes no runtime source or protection. Credential-free executed collector scripts are archived in the capsule. Memory-only credential session used the verified API CA and was closed before sealing; no Secret API read or credentials delivered to probe Pods.

## Preservation and disposition

All **21 named qualification Jobs** are suspended/active zero at close, including all four original R2 clients. The original18JobUIDs/resourceVersions are unchanged. Sink Deployment spec/generation, Ready state, Pod/Service binding and all pre-existing NetworkPolicy specs/resourceVersions stayed unchanged. Only the three new v2 SA/immutable ConfigMap/source-egress policy/Job bundles were created; cleanup/deletion/prune remains disabled. No Kafka topic data or producer/consumer test. Source packages stay disabled and no next case is armed.

The original v1 inconclusive capsule/result remains unchanged. This successful revised attempt closes the selected NET-H runtime gap and exercises the corrected collector; it does not erase the prior collector failure or prove hostile administrator/privileged/host-network/multinetwork/external-client isolation, full tenant Secret/admission isolation, durability/recovery or service release.

[Sealed capsule](../qualification/r3/r3-02/net-h-v2-run-2026-12-01/) and exact coordinator copy `docs/reviews/r3-net-h-v2-pass-2026-12-01/`; artifact receipt `docs/reviews/r3-net-h-v2-validation-2026-12-01.json`. Retain through at least 2026-12-08T10:26:04.950583+00:00; no automatic deletion. C0 artifact/source assessment, not independent concurrence. Acquisition result is local/unpublished.

**Three security/payload/quota items remain:** broader tenant credential/workload isolation (not claimed for the accepted trusted-owner sandbox), payload limits and quota/fairness. Recovery/no-loss, final continuity/capacity and operational/release acceptance remain separate.

## Publication disposition

The owner subsequently authorized committing and pushing this result, its sealed sanitized capsule and the qualification updates. Publication preserves capsule bytes and historical acquisition labels. No test, live cluster command, Job/deletion change, Kafka topic data or next-case activation is part of this publication. The owning commit and fetched remote blob verification are recorded in the coordinator publication receipt.
