# Offline compilation and source review

**Follow-up:** [Offline behavioral coverage now passed](behavioral-review.md). Earlier compilation-only findings below are the historical snapshot; live deployment remains disabled.

**Java and Python compilation passed. No tests or probes ran.** Deployment and execution remain disabled, both new Jobs remain suspended, and all source-commit/authority/window/approval fields remain unset. Deletion and existing client Jobs were not touched; no cluster or external network access occurred.

## Commands and environment

- Java: cached AUTH base-image Red Hat **javac21.0.12**, extracted locally from digest-verified layers. `javac -proc:none --release 17 -Xlint:all -d <temporary classes> source/TlsBoundaryProbe.java` returned0, no diagnostics. This matches the proposed source language level; it does not execute the class or validate the source-launcher/network path.
- Python: local **Python3.9.25**, `py_compile.compile(..., cfile=<temporary path>, doraise=True)` returned0, no diagnostics. Candidate module was not imported or executed. Exact target interpreter patch/runtime is not asserted.
- JDK tools: `javap --module java.base -p -c` inspected the cached21.0.12 X509TrustManagerImpl, HostnameChecker and standard exception classes. These are primary version-specific binary observations, not a test of the hostname candidate.

`evidence/compile-review/result.json` records exact commands, source/class/compiler hashes, diagnostics and limitations. Class/pyc files were written under `/tmp`, not packaged as executable artifacts. Initial extracted compiler setup lacked a symlink target for tzdb.dat; copied that target from the same cached image, then the unmodified candidate compiled cleanly. Both setup diagnostics and clean compilations are retained. No source failure or test was concealed.

## Corrections made during source review

| Finding | Source correction | Assurance limit |
|---|---|---|
| Generic socket-aware certificate failure could masquerade as hostname denial | Require stock CertificateException with no nested/suppressed error, exact java.base HostnameChecker.matchDNS origin and X509TrustManagerImpl.checkIdentity caller, in addition to valid chain, known matching correct DNS SAN, absent wrong DNS SAN and same leaf controls | Stronger source-level provenance; actual exception/stack behavior still needs behavioral validation. An empty/changed stack fails closed. |
| Suppressed close error after negative handshake could be ignored | Produce CLOSE_FAILED_INCONCLUSIVE rather than accepting the negative | Not a tested close-failure/termination guarantee. |
| Java patch prefix could accept another version | Compare exact java.version21.0.12 and major21; retain fixed image digest | Compiler pass is not running-image attestation. |

Pinned bytecode shows HTTPS checkIdentity uses a requested SNI name before falling back to the socket peer name. Empty SNI in every phase is deliberate, so the mismatched peer name cannot be bypassed by a correct SNI. Bytecode also shows DNS mismatches originate from the standard CertificateException construction in HostnameChecker.matchDNS; standard exception constructors preserve their origin stack. Algorithm/path failures without that exact origin do not meet the new acceptance predicate. No exception messages, internal stacks or raw provider logs are exported by the proposed probe.

C0 accepts **fresh TLS-only controls** for the narrow chain/name claim. The prior C6 proposal's TLS-plus-metadata wording remains versioned; successful AUTH own-topic metadata is historical supporting evidence. No fresh SCRAM/metadata result, Kafka SDK behavior or new independent C6 concurrence is inferred. This removes the control-scope ambiguity without adding Kafka requests.

Disabled ConfigMap source copies, profiles and source locks were refreshed to the corrected bytes. The original published preparation remains available at02364e6; sealed AUTH evidence is unchanged. New source is local/unpublished in this work step.

## Still unqualified

No behavioral fixture, TLS connection, Java probe main, supervisor main, container, Pod or cluster command ran. Offline validation of exact hostname/PKIX classification, false-positive rejection, SNI behavior, redaction and containment remains pending. Later live readiness and explicit per-case run authority remain required for execution. Neither KCA nor KHOST is closed by compilation.

Within the existing **Security boundaries, payloads, quotas** scope there are **11 remaining acceptance items: 9 security cases + R3-04 payload + R3-05 quota/fairness**. See `evidence/compile-review/remaining-items.json`. These are not11individual commands; preparatory operations belong to those items and do not create new acceptance cases. The nine include KCA/KHOST, sink CA/hostname, foreign-topic metadata, read-only admin API, forbidden Kafka peer, forbidden sink peer and unprivileged Secret/workload authority. Broader Registry resilience, recovery, continuity/capacity and release remain in their separate existing areas.
