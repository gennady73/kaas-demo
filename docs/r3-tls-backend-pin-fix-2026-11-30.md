# R3-TLS-LIVE-01 fixed offline

The probes now pin one numeric broker address for all phases while keeping the bootstrap DNS verification name, real CA, HTTPS verification and same-certificate guard. Connected peer IP is exported and checked. There is no DNS/service fallback or automatic retargeting.

**39Java assertions and60Python tests passed.** Regressions cover distinct valid certificates for one DNS identity, fixed-backend CA/hostname control sequences, unchanged certificate rejection, Ready endpoint selection, stale/invalid pins and UID/address drift, plus existing containment/redaction. [Detailed change and evidence](../packaging/r3-kafka-tls-probe/backend-pin-fix.md).

The concrete disabled proposal selects the historical broker0endpoint `10.131.0.19`. It is explicitly stale; later activation must refresh and bind a currently Ready Pod UID/address and observation time. Runtime refuses stale readiness. New `v2-r1` Job names avoid modifying or reusing the failed first attempt.

Deployment/execution/deletion remain disabled. All four original client Jobs, prior AUTH and failed KCA Job were untouched. No cluster access, live tests, Kafka protocol requests or topic data occurred. The original inconclusive result remains unchanged. Live KCA/KHOST acceptance is still pending. Files are local and not committed/pushed in this task.
