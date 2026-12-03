# R3-07 exact bounded run — prepared for approval, NOT authorized

Source implementation: **2c267ccb450e96dbe0005ed0eeaadf8ef581fb0c**. Read-only platform/process readiness passed at **11:27:46 Israel time, December3**. No test, seed, Job creation, signal or restart occurred. R3-08 stays suspended; all existing Job states were preserved.

## Proposed window and scope

**December3, 11:40–12:00 Asia/Jerusalem (09:40–10:00 UTC).** This is a proposed20-minute window, not permission to execute. If approval arrives too late or the window expires, reissue a fresh window with current guards; do not squeeze an unsafe attempt into the remaining time or silently extend it.

| Bound item | Exact proposal |
|---|---|
| Cluster | sandbox3088, existing shared `kaas-dev` |
| Pod / container | `kaas-kafka/kaas-dev-dual-role-1` / `kafka` |
| Approved-target candidate UID | `a37dd96a-ff4d-48a0-892c-809bdd145120` |
| Observed restarts |5; expected delta exactly+1, becoming6 if the baseline is unchanged |
| Persistent storage | Existing `data-kaas-dev-dual-role-1`; same Pod/node/PVC/PV identities required |
| One disruption | One SIGTERM to the verified immediate Kafka-Java child of Tini, using the exact pinned guarded program in `fault-program.sh.disabled` |
| Signals/retries | Maximum one attempt; no second signal, broker SIGKILL, Pod delete, rollout annotation, retry or forced restoration |
| Data |32 seed originals plus2 post-recovery probes =34 ×1024 =34,816 value bytes, no real tenant data |
| New temporary objects | Four sequential Jobs + four immutable source ConfigMaps: two metadata-only Jobs and two data Jobs; existing service account/trust/credential/PVC references |
| Resources | Existing100m/256Mi requests,1CPU/1Gi limits per worker; no new PVC, quota change or resource-limit increase |
| Deadlines |120s/worker,900s fault→reconciled/stable stop,60s polled final stability,1200s whole/approval window; SRS target remains10800s |
| Closeout | Export/reconcile journals and offsets, hold all new terminal Jobs, preserve original clients and existing config, no deletion or external notification |

`observed-target.json` records current node, Pod/container/image/PVC/PV identities and observed process tuple. The observed Java PID646 is **evidence only**: its15-second process binding has expired and must never be replayed as a command. The pinned driver rechecks the approved Pod UID, obtains a new guarded PID/start-ticks/command-hash tuple immediately before the signal and checks it inside the container. The approval is for that exact guarded method and Pod, not a guessed/stale PID. Any intervening identity/version/health change requires a readiness refresh and review.

## Ready checks and execution barriers

Verified read-only: three Ready brokers, healthy metrics/quorum indicators, broker1 not the active controller; installed3.2.1-10 operator Succeeded; unchanged image/container/restart/storage identities through the refresh;51 unchanged Jobs/0active,35 held including the original four clients; three Bound gp3 claims; namespace UID allocation compatible with the worker; eight required permission decisions allowed; four credential references exist through metadata-only negotiation; public CA valid into2027; evidence sink Ready and981,700,608 bytes available. No filesystem write probe or authentication/producer/consumer connection was attempted.

Actual partition leaders/replica sets and group offsets were not queried with a Kafka client or a new Job under this read-only request. The source's first approved metadata-only phase must establish leader0/ISR{0,1} and no group lag before seeding; it aborts with no seed/fault on a mismatch. Then32 actual ACKs, unread range16 per tenant and exported/audited journals are mandatory fault barriers. No missing/ambiguous seed or unavailable export can admit the fault.

Inherited backend durability, VSAN/ODF, rolling/full/infrastructure restarts, leader failover and sends in flight are outside this controlled same-Pod follower-process case. No positive Request-quota test or continuity run is added.

## Disabled artifacts

- `profile.disabled.json`: unique run `r3-payload-r307-20261203a`, exact data/time contract, false execution/deletion/notification flags.
- `approval.disabled.json`: observed Pod UID, profile and implementation hashes, proposed window; **live_execution=false, one_controlled_fault=false, authority_reference=null**.
- `restart-intent.disabled.json`: target, object names, budgets, admission barriers and a future execution command/output-directory binding.
- `rendered/*.yaml.disabled`: four suspended Job/source templates with false runtime gates and no worker start timestamp. Runtime offsets/start times can only be filled during a later approved execution.
- `source-references.json` and `sha256.json`: exact source/action/config/evidence linkage.

Do not invoke the live command or edit the approval gates under the current authority. After an explicit owner approval of this whole bounded run/window, record that authority and only then enable its temporary approval file; the source profile remains false as required by the pinned CLI. Driver source, image and scope do not change. All live guards and the approval window must still pass at the point of execution.

No test suite, k6 inspect/run, image build, Argo registration/sync, workload, broker action, resource change, deletion, notification, commit or push was performed to prepare this packet. Evidence is in `qualification/r3/r3-07/readiness-2c267cc-2026-12-03/` with a workspace second copy. The memory-only session is closed; credential values are absent from the packet.
