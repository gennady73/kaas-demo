# NET-K Kafka network boundary — December1, 2026

**PASS_SCOPED_NET_K.** One first-time bounded permitted / forbidden / permitted sequence completed under the user's two-hour autonomy request. Three application-level connect attempts total, one per new Pod, no retries, **zero application write calls, Kafka protocol/HTTP requests, topic values or credential mounts**. Kernel SYN retransmissions were not counted as application attempts.

| Phase | Actual TCP outcome | Observer ms |
|---|---|---|
| positive_before | CONNECTED | 3 |
| negative | TIMEOUT | 5006 |
| positive_after | CONNECTED | 93 |

The target was the same Ready kaas-dev broker Pod/IP/ServiceUID on9093 throughout; source placement used that same worker. First Job start to final Job completion was198.983333seconds, below the240second sequence budget. Each source retained5second connect/12second observer/15second outer/30second Job bounds,25mCPU/32Mi requests100mCPU/64Mi limits, one Pod/no retry. An8second post-observation hold inside the outer cap enabled read-only forwarding capture; it added no connection. No broker change, rollout, new image/PVC or tenant ACL change.

## Why the timeout is corroborated

The negative came from the new restricted `kaas-r3-negative-peer` namespace, which is outside the two namespaces admitted by the actual broker9093 policy. Both controls came from kaas-demo and connected to the identical broker. Full actual source/target/namespace labels, policy union, CNI health, selected interfaces and fresh endpoint bindings were captured. The negative source's explicit new egress policy allows broker9093; there was no pre-existing selected source egress policy to confound that result.

Read-only OVN tracing with the actual source IP/MAC/logical port and target showed the explicit source egress allow at `ls_in_acl_after_lb_eval`, then broker outport selection and the target ingress default deny. The installed SB logical flow `e07eefdd-9278-41ca-9d85-0e78163c6a44` maps through its observed abbreviated stage hint to NB ingress-drop ACL `d51e421e-0341-4e39-8f72-02947843d2e9`; uniqueness was verified against all current NB ACL UUIDs. An actual OpenFlow replay for the captured source interface matched the corresponding cookie and ended **Datapath actions: drop**. The corrected final-positive OpenFlow replay output to the target interface and its actual TCP control connected.

This joins actual socket controls/outcomes to the intended installed enforcement layer; **timeout alone was not promoted to PASS**. The replays use a representative SYN sourceport45000, not a captured ephemeral port or packet. They do not independently count the probe's wire packets or attribute aggregate flow counters to it. No packet/--generate argument was supplied. These semantics were checked against the [OVN trace manual](https://www.ovn.org/support/dist-docs/ovn-trace.8.html) and [Open vSwitch3.5.2 trace documentation](https://github.com/openvswitch/ovs/blob/v3.5.2/ofproto/ofproto-unixctl.man).

## Prepared source and prerequisite changes

Frozen network source/lock, profiles and bundles were checked at40868097f633d2b095ae87448e5c6042f8043d26. The existing runner image41f328c8 was reused, actual imageID/SCC/PodUID/downwardUID/profile/source-lock/stdout/termination/exit checked per phase. All three Pods exited0 normally with zero restarts. The source observer appropriately reports OBSERVATION_COMPLETE_NOT_QUALIFICATION; the separate evidence join establishes this scoped boundary result.

The negative namespace used restricted Pod security and normal allocated SCC. The prepared get-only Role permits only `kaas-r2-runner-05a3f2d` image layers; its RoleBinding names only the new negative source SA. Canonical-group permission checks allowed that image and denied the sink image and Secret access. This is a narrow image-pull review, not general tenant Kubernetes isolation. No Secret was read/copied or mounted and no API token was delivered to probe Pods. The namespace/Role/Binding/SAs/source policy/Job artifacts remain for owner disposition; no automatic cleanup, pruning or delete occurred.

The first positive's read-only trace had insufficient conntrack-state assumptions and an installed CLI option-format mismatch; its trace is preserved/excluded from the enforcement join. Its canonical CONNECTED result remained valid and was not rerun. Negative and final-positive trace options were corrected before those first attempts. A later strict fullUUID collector join failed closed on an observed8char SB hint; unique-prefix mapping was validated with3new pure regressions and reused the completed observations, without another connection. Earlier7default/OVSDB collector tests and15observer tests were not repeated. Exact observer/helper versions and errors are retained; the frozen observe.py never changed.

## Preservation, evidence and limits

All **18** Jobs were suspended/active0 at close (one NET-K Job is in the negative namespace). Original15UIDs/resourceVersions were unchanged, including all four R2 clients and the three held NET-H Jobs. Kafka remained Ready with unchanged spec/generation/target binding; existing source/target NetworkPolicy specs/resourceVersions were unchanged. Deletion and external notifications remain disabled; NET-H was not restarted and no automatic next case is armed.

[Sealed capsule](../qualification/r3/r3-02/net-k-run-2026-12-01/) contains source/preconditions, namespace/image authorization, exact executed envelopes, one-start per phase, current Pod/label/image/result/termination snapshots, installed OVN/OpenFlow data and the explicit enforcement join, original errors/corrections and final cross-namespace preservation receipts. Shared copy `docs/reviews/r3-net-k-pass-2026-12-01/`; artifact receipt `docs/reviews/r3-net-k-validation-2026-12-01.json`. Retain through at least2026-12-08T09:17:46.353851+00:00; no TTL/delete. Memory-only credential session closed after final read-only checks; future storage survival is not tested by custody instructions. Local/unpublished.

**Four runtime security/payload/quota items remain:** NET-H (collector-stopped attempt inconclusive), SECRET broader tenant/admission boundary, payload and quotas. This result covers the selected ordinary-pod/namespace/default-network path, not hostNetwork/privileged/multinetwork/external-client bypass, hostile Kubernetes administrators, recovery, no-loss, continuity/capacity or production release.
