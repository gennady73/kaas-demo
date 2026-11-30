# R3-TLS-LIVE-01: deterministic backend comparison

**Fixed offline; regression tests passed. Live KCA/KHOST qualification remains open.** No cluster access, live TLS test, Kafka data or Job change occurred.

## Change

The TCP target is now a **numeric Ready broker endpoint**, independent of the TLS verification name. All three phases receive the same address. Java parses it as canonical private IPv4 using `InetAddress.getByAddress`, without DNS resolution or fallback. It connects directly to that address on9093 and exports the actual connected `peer_ip`. The supervisor requires that value to match the immutable profile pin in every phase.

TLS still verifies `kaas-dev-kafka-bootstrap.kaas-kafka.svc` for valid-name phases, using the real CA and HTTPS endpoint identification. KHOST still uses the deliberate nonmatching verification name for its negative. Empty SNI remains identical in all phases. **The same-leaf certificate guard remains enabled**; a different leaf on the pinned endpoint remains nonpassing. No list of acceptable changing leaves, trust-all manager, hostname bypass, retries or service-name fallback was introduced.

Selection filters saved EndpointSlice/Pod observations for the exact Kafka namespace/Service ownership, TCP9093, IPv4 address, Ready/serving/nonterminating endpoint, matching Pod UID, Running/Ready Pod and expected Kafka labels. Selection is deterministic by Pod name then address. Ambiguous duplicate addresses fail. `revalidate_backend_pin` rejects changed Pod UID/address/Service UID or loss of readiness without choosing another backend.

A pin carries its Pod/Service/EndpointSlice identities, resource version, snapshot fingerprint and observation time. Runtime requires an observation age no more than300seconds and future skew no more than5seconds, checked before every phase. Missing, stale, nonliteral or drifted values fail before any fallback could occur. TLS cannot itself attest a Kubernetes Pod UID: the later run observer must verify the binding before start and after termination. A new Ready pin may be chosen during authorized readiness **before arming**, never silently during the attempt.

## Disabled historical proposal

`disabled/backend-pin.proposed.json` selects `kaas-dev-dual-role-0`, `10.131.0.19`, UID `256b20a4-c4a8-4858-b787-760e8074ea96` from the sealed November30snapshot at13:35:31UTC. This is **not fresh readiness** and cannot be used unchanged for a new execution. It is included to make the disabled package concrete. Both shipped profiles remain execution/deploymentfalse with authority/window/source commit unset; deletion staysfalse.

`tools/prepare_backend_pin.py` reads only local sanitized snapshots, writes a proposal and never contacts a cluster or arms a profile. Later authorized readiness must export fresh observations, select/verify the binding, then set a finite approved profile/window. The code's freshness gate rejects this historical pin even if someone merely flips execution flags.

New disabled resource names use `v2-r1`, preserving the failed `kaas-r3-kca-v1-r1`, prior AUTH and four original client Jobs. No new objects were registered. Existing image digest, CPU/memory budgets,90second client/20second phase/120second Job/3connection limits and zero-Kafka-protocol scope are retained.

## Regressions

**39Java assertions passed under cached JDK21.0.12;60Python unittest cases passed under3.9.25.** [Structured result](evidence/backend-pin-fix/result.json), [selection provenance](evidence/backend-pin-fix/selection-provenance.json), [test source](../../tests/kafka-tls-probe/README.md).

- Two synthetic backends with the same trusted DNS identity present different valid leaf certificates; the existing certificate guard refuses the switch. This reproduces the unsafe comparison assumption, not the original sandbox's unrecorded peer attribution.
- Real127.0.0.1 fixed-backend sequences complete correct-CA/wrong-CA/correct-CA and correct-name/wrong-name/correct-name controls on one listening endpoint, with unchanged leaf and connected address. Certificates contain the DNS name, so correct-name success does not depend on trusting an IP identity.
- Numeric-address rejection, deterministic Ready selection, wrong service/port/labels, ambiguous addresses, Pod UID/address drift, stale/boolean readiness and no-DNS/no-fallback behavior are covered. Supervisor checks every phase's selected address and still rejects leaf changes.
- Existing redaction, profile/source/window/schema guards, output/deadline, evidence/symlink failure and actual local process-group/signal containment tests remain passing.

Synthetic keys remain temporary and unexported. No production fixed-endpoint main, Pod, container or sandbox certificate connection was run. Original inconclusive KCA and successful AUTH capsules are unchanged. This fix does not retroactively prove which broker produced either recorded live fingerprint or that the old negative typed PKIX check passed.

## Remaining boundary

Publish/pin the tested correction before any later specifically authorized KCA attempt. Refresh/revalidate the selected binding immediately before starting and after stopping, preserve all existing Jobs, and allow one attempt only under its finite window. Hostname remains disabled until separately selected. The nine C6 live gaps and eleven security/payload/quota acceptance items are unchanged; this closes the source defect/regression work, not live qualification.
