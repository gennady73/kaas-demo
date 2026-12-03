# R3-07 recovery driver — implemented, offline validated, live disabled

This implements the December2 bounded controlled-follower plan end to end. The seed/export/fault/recovery/stability barriers, native worker source, real `oc` adapter, one-shot controller and evidence auditor are present. No new native image build is needed: source is mounted into the existing digest-pinned R3-04 runner, whose binary was checked with init-only `k6 inspect`.

**No live recovery run or broker restart occurred.** `profile.disabled.json`, `approval.disabled.json` and every rendered Job remain disabled/suspended. Offline models and init inspection do not qualify runtime recovery or inherited infrastructure persistence. R3-08 is suspended by the owner for later real-environment testing.

## Implemented sequence

1. Require a specific approval with the profile SHA, implementation-lock SHA, target Pod UID, authority reference and a current window no longer than20 minutes. Default CLI mode only renders disabled inputs and makes no cluster calls.
2. Refresh Kafka/topic/user/node/PVC/PV/metrics and original Job state. Require three dual-role brokers, no pressure/unrelated active Job, held original clients, healthy ISR/quorum and a non-active-controller target broker1. Record actual separate tenant offsets with a metadata-only worker; never reset or equate them.
3. Freeze the runtime plan/hash. Two native VUs in one bounded seed Job write16 ACKed1024-byte values per tenant. Keep seeds unread; close clients and hold the terminal Job. Native journals use exclusive creation/fsync. Export/fsync both journals into the workspace, verify native seals/hash chains and every intent/ACK/offset/checksum. No valid export/audit means no fault.
4. Recheck unchanged identities/configuration/jobs and full health. Inspect Tini's immediate Java child through `/proc`, require the Kafka main class and pin PID/start ticks/command hash plus container/Pod identity. The exact process binding is created read-only and expires after15 seconds.
5. Fsync the one-shot fault intent BEFORE signalling that verified Java child once with SIGTERM. No Pod/node/PVC deletion, rolling annotation, broker SIGKILL or automatic repeat exists. The kubelet's verified Always policy must restart the container. A process-binding/UID/window mismatch stops before signalling.
6. Observe the same Pod/node/PVC/PV and one target container restart with a new container ID, unchanged other brokers, and restored health. No second signal is attempted, including after a timeout/uncertain receipt. An uncertain receipt can never produce a final controlled-fault PASS.
7. The recovery Job first checks retained seed offsets and unchanged committed group baselines, then writes one probe per tenant and reads/checksums/durably records/commits all17 expected messages per tenant. Close clients, hold the terminal Job and export/audit both journals. A final metadata-only worker verifies actual committed=end=baseline+17, no group members and retained seed range.
8. Verify60 seconds of polled health and stable recovered container identity. Total fault→reconciled/stable time must stay inside900 seconds and the unchanged10,800-second SRS target. Check all prior Jobs/configuration and hold all newly created terminal Jobs at close. Save actual results and never arm a next run.

The two metadata workers are read-only Kafka observations, with no original-value traffic. There are at most two sequential data Jobs plus two sequential metadata Jobs, each bounded by120s/backoff0, using the existing worker requests/limits and evidence PVC. The data budget is34×1024=34,816 original value bytes. A native worker failure/ambiguous ACK prevents fault admission or produces an incomplete post-fault result; there is no application resend.

## Files and responsibilities

| File | Responsibility |
|---|---|
| `core.mjs`, `worker.js` | Bounded two-tenant seed/recovery, payload/offset checks, durable receipt-before-commit and close/seal |
| `inspect.js`, `launcher.py` | Read-only offsets/topology and pinned-source/binary/start-time checks; finite process deadline |
| `audit.py` | Independent implementation path for journal seals, exact sets/offsets, checksums and malformed evidence rejection; no external effects |
| `coordinator.py` | Fault admission barriers, durable one-shot intent, whole recovery clock/stability and fail-closed results |
| `adapter.py` | Explicitly gated real Kubernetes/worker/export/process operations; original Jobs are never changed; only new terminal Jobs can be held |
| `main.py` | Disabled rendering by default; exact source/profile/UID/window approval gates before constructing an enabled adapter |
| `implementation-lock.json` | Exact implementation and imported input hashes; approval must bind this lock's own SHA |
| `validation/` | Saved offline worker/controller/adapter/auditor tests and real-binary init inspection; no live result |
| `rendered/` | Suspended/disabled example inputs; no Argo registration |

The audit reuses the existing sealed-journal byte/chain parser and separately verifies recovery semantics, including independent nonnegative offsets, exact event shapes, receipt/commit ordering, boolean/unsafe counter rejection and the expected ACK sets. This is implementation assurance, not an independent C3 reviewer sign-off.

## Local-only commands

From this directory, with Node, Python3/PyYAML and local source inputs available:

```sh
node test-core.mjs
python3 -m unittest -v test_driver.py
python3 main.py --out /tmp/r307-disabled-review
```

The third command only renders suspended Jobs with false execution flags. It does not contact OpenShift. A live path exists behind `--run --approval <specific-approved-file>`; do not invoke it under the current disabled authority. Existing local CLI authentication is used only by that later explicitly enabled adapter; no token/password is embedded or stored by the driver.

## Boundaries and failure behavior

- Coverage is one controlled follower-process/container restart with preserved mounts. It does not prove leader failover, abrupt/rolling/full/infrastructure recovery, media survival, production capacity or exactly-once business effects. RF2/minISR2 may block affected writes while one ISR is absent; sends are intentionally quiescent during this case.
- Before/after metadata, direct broker gauges and controller conditions are polled evidence, not continuous per-request tracing. Desired topic retention policy and the reconciled CR are checked; out-of-band backend configuration drift is not independently described through tenant DescribeConfigs permissions. Keep that owner-controlled scope explicit in live acceptance.
- Process identity is guarded on the client by Pod/container UID and inside the container by PID/start time/command hash. Kubernetes exec has no atomic Pod-UID precondition; these compounded checks reduce name/restart races. Stop on any mismatch. The installed process layout must match the guarded Tini→Kafka-Java pattern or no signal is issued.
- A hard native/Job deadline can leave an incomplete journal/ambiguous attempt. Keep that record and reconcile it; never retry or declare loss from a missing ACK alone. If a new Job is still active, the driver will not manually suspend it in a way that deletes its Pod; it reports a containment-review failure while its preconfigured finite deadlines apply.
- A failure does not roll back a signal. Normal restoration uses the unchanged container policy; no forced repair, broker scaling, ACL/ISR/retention change, deletion or notification is provided. A replayed/crashed coordinator output directory and existing Job identities cannot be reused to re-inject.
- Inherited DEP-PERSIST-01 remains open for the broader storage/infrastructure claim. The same-Pod process case can be assessed without pretending that gp3 observations qualify VSAN or planned ODF.

Remaining before LIVE execution are operational inputs, not another driver implementation phase: publish/review exact source hashes; renew access if needed; refresh/bind actual process/Pod/PVC/quorum state; provide the specific fault/window approval. No live authority is requested or inferred by the offline test results.
