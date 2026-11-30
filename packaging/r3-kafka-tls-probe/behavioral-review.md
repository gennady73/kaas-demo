# Offline TLS behavioral review

**Offline follow-up:** [Fixed backend pinning and regressions](backend-pin-fix.md). The original live/earlier test result below remains unchanged; no live rerun.

**PASS:22Java assertions and42Python tests; no live tests.** Both proposed case deployments remain disabled. These are different counts: Java assertions share a synthetic loopback fixture driver; Python has42unittest cases. No64-live-test or production qualification claim is made.

[Structured result/source hashes](evidence/behavioral/result.json), [Java receipt](evidence/behavioral/java-result.json), [Python log](evidence/behavioral/python-tests.stderr), [test sources and commands](../../tests/kafka-tls-probe/README.md).

## What ran

The cached pinned Red Hat Java21.0.12 compiled production TLS source plus a separate test class. Real TLS servers bind/connect only literal127.0.0.1 with generated CA/leaf certificates. Correct trust/name succeeds; unrelated trust triggers typed PKIX rejection; a nonmatching verification name triggers the exact native DNS checker after a valid chain. The leaf stays identical across controls and negatives. Both client settings and successful server sessions observe no SNI. Malformed/expired/missing-SAN/wildcard/name-including-bad-name fixtures, generic errors, text-spoofed errors, algorithm-constraint failures, wrong-phase/type and suppressed close failures are not accepted as hostname/CA proof.

Python3.9.25 runs local fake phase providers and subprocess fixtures. It verifies both successful case sequences; failed/absent controls, forbidden success, wrong-layer/stage/leaf/trust, source/profile/authority/window problems, boolean counters, unknown outcomes and output overflows are nonpassing. Raw synthetic provider text and inherited sensitive environment sentinels are excluded from normalized results. Actual local children, a SIGTERM-resistant descendant process group and a real SIGTERM during the first phase terminate with nonpassing results; the first-phase stop is INCONCLUSIVE with no invented completed event.

Evidence/symlink failures and final deadlines return nonzero with normalized nonpassing stdout. A provisional result file can exist before a later finalization error: **file alone is never acceptance**. Matching stdout/termination plus normal timely exit and source/runtime identity remain required. Local evidence tests do not establish infrastructure durability.

## Source change and execution history

To avoid invoking the fixed sandbox endpoint, the existing socket configuration, observation and handshake classifier were extracted into package-private methods. The production main still fixes endpoint, trust paths, allowed cases/phases and verification settings and calls those same methods. Test-only address/key/server code stays outside the deployment package.

The first seam compile needed a declared SocketException; corrected before any Java behavioral run, with diagnostic retained. Initial40Python cases passed, then added descendant/actual-signal coverage; final42pass. The saved portable loopback driver was run against final source and22assertions passed. Python was last rerun after its documentation header was updated so the recorded source fingerprint is exact. No classifier failure or runtime retry was concealed, and no sandbox probe was attempted.

## Limits and next boundary

No cluster calls, images/containers, live Kafka, Kafka protocol requests, topic data, notifications, deployment or existing Job mutations occurred. Original four client Jobs and the completed AUTH Job are untouched; no new live status is asserted. Deletion remains disabled.

This validates selected code under local fixtures, not sandbox Pod admission, target CA mounts, actual listener behavior, forbidden-peer isolation, source-launcher integration, container Job watchdog or production compatibility. No new independent C3/C6 concurrence is claimed. KCA/KHOST remain unqualified on the sandbox; all nine C6 live gaps and eleven security/payload/quota acceptance items are unchanged. Next, publish/pin tested sources; any later bounded live attempt requires its explicit authority/window and applicable readiness refresh. No further test campaign or deployment is initiated by this record.
