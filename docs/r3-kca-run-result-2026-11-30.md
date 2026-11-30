# Wrong-CA probe: one attempt, inconclusive

**Offline follow-up:** [Fixed backend pinning and regressions](r3-tls-backend-pin-fix-2026-11-30.md). The original live/earlier test result below remains unchanged; no live rerun.

**R3-02-KCA remains unqualified.** The single authorized run at `65738ed66c673d9843a085c9eebcd670e2832a99` stopped on a changed leaf certificate between the correct-CA control and negative connection. No retry, hostname probe or final positive connection was attempted. No Kafka protocol requests or topic data were sent.

| Phase | Outcome | Chain accepted |
|---|---|---|
| Valid CA before | TLS_OK | true |
| Unrelated CA | PEER_CERT_CHANGED_INCONCLUSIVE | false |
| Valid CA after | Not attempted: stop condition | — |

Client runtime12.786seconds; external observation reached terminal state after22.874seconds. Exit100/PodFailed is the expected nonpassing disposition; it is not a deployment-health PASS or proof that Kafka security failed. Two recorded TLS connection attempts, one negative, no automatic retry. Source allowed at most3connections/90second client/20second phase/120second Job. The typed negative result was overwritten by the peer-change guard, so **do not claim PKIX rejection passed** from this transcript.

## What readiness and runtime established

Fresh read-only checks: Kafka/current generation Ready; three Ready brokers and ready9093endpoints; public CA ConfigMap equals operator listener CA and differs from the valid unrelated fixture; public CA dates inspected; image present at expected digest; namespace group range/resource constraints/policies/DNS/scoped create/patch/log permissions checked; original four Jobs plus prior AUTH Job suspended/active0 and unchanged. No credential Secret was read. An optional image metadata-name receipt assumption caused a local KeyError; corrected using the cached successful response before registration, without repeating initial discovery or starting a TLS attempt.

Created only the new KCA tokenless ServiceAccount, immutable armed source/profile/public-fixture ConfigMap, unique-label NetworkPolicy and suspended Job. User authorization supplied the finite600second window; only this new Job was started once. The hostname profile/resources stayed disabled and untouched. Published default preparation files remained byte-identical and disabled.

Actual Pod `kaas-r3-kca-v1-r1-gtfkp` used restricted-v2 and the expected image digest `41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a`. Source lock `fc6fff920822452a8f28eb7c7f6485dc0b3fbd6d9b6727f5b24bdda8c828a9f7` and armed profile `7ca2ec2b0436ce1603344aa627023e300d25d5b8396bb0a7a02de508cd70e34f` match the result. TLS controls use HTTPS hostname verification and empty SNI; correct-CA control succeeded on the selected source/runtime path. No password or SASL/Kafka application operation was used.

## R3-TLS-LIVE-01

Observed leaf SHA-256 values differ:

- Positive: `6dbba28f67b73a3450e135f90259e77799b32263ba35e51e4c61a7db38a5d9e1`
- Negative: `89c3cdf76f2cc74b5b24044c9f99af2b00bd40ed4497a7222107d34f64667a68`

Readiness shows the bootstrap Service routes to three ready broker endpoints. Independent connections through it can select different broker certificates. That is a plausible explanation of this guard failure, **not confirmed attribution**: this source did not export actual connected peer IP. Certificate rotation or a specific broker identity was not established. No extra TLS connection or broker-private-key read was made to investigate.

The source currently assumes one leaf across repeated bootstrap-Service connections. The offline fixture had one server and did not exercise multi-backend selection. The guard correctly refused ambiguous acceptance, but the setup is unsuitable for deterministic same-peer comparison across a load-balanced bootstrap name.

**Proposed next source fix, not performed here:** pin one currently Ready broker endpoint address for all phases, while retaining the correct bootstrap DNS verification name, real CA and same-leaf guard. Review/profile-bind the address against readiness and add a local multi-backend regression. Do not remove the guard, relax TLS or change the broker certificate/DNS. Publish/test that correction offline before considering a separately authorized new live attempt. KHOST should remain disabled meanwhile because it shares this transport assumption.

## Closeout and custody

New Job `kaas-r3-kca-v1-r1` reached terminal failure, then was suspended/active0; one failed Pod retained, zero restarts. Original four client Jobs and previous AUTH Job have identical UID/resourceVersion/suspend/active projections before/after/close. Kafka remained Ready at unchanged generation. No topics, users, ACLs, broker settings, Registry/deletion configuration or notifications were changed. Deletion remains the owner-selected disabled policy; this run made no Registry API calls and does not claim a fresh dynamic-property check.

[Sanitized runtime capsule](../qualification/r3/r3-02/kca-run-2026-11-30/) includes readiness, actual operations, armed historical inputs, watch/terminal/suspension receipts, source-driver snapshots and observer notes. Stdout-derived result and independently retrieved termination JSON match. Ephemeral `/evidence/result.json` was written before those channels by the reviewed supervisor, but was not separately read after exit. No third independent file or durability claim is made. The generic observer's expected-PASS assertion was nonpassing; final conclusion uses the actual target result rather than that generic assertion category.

A hash-verified second copy is retained at shared workspace `docs/reviews/r3-kca-v1-r1-2026-11-30/`. Retain sandbox Job/Pod and records at least through **2026-12-07T13:38:59Z**; no TTL, cleanup or automatic rerun. Memory-only authenticated session closed. No commit/push or source fix performed in this execution task.

The remaining count is unchanged: nine C6 live gaps, plus payload and quota/fairness = eleven area acceptance items. This run closes none of them and does not reopen the successful AUTH case.
