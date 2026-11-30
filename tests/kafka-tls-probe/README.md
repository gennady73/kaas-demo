# Offline Kafka TLS probe tests

Only synthetic loopback TLS and local supervisor fixtures. No sandbox credentials, cluster API, Kafka application data or remote host connection is used. The fixed production probe main is not invoked. Java calls the exact package-private trust/socket/observation/classification methods; Python imports definitions and exercises main with temporary fake profiles/phase providers, and child containment with local Python processes.

Run from the repository root, with the cached pinned JDK21.0.12 and local Python3.9 available:

```bash
python tests/kafka-tls-probe/run_loopback.py
/usr/bin/python3.9 -B -I tests/kafka-tls-probe/test_supervisor.py
```

The loopback driver uses local Python's cryptography package for temporary CA/server certificates and PKCS12 keys, deleted at completion. `KAAS_TLS_JAVA_HOME` may select the local pinned JDK; default is the cache used for compilation. It never downloads a JDK or starts a container. Literal127.0.0.1 binds/connects use ephemeral ports; successful server sessions and client parameters assert empty SNI. Production endpoint constants and CLI are unchanged.

Expected current result:39Java assertions and60Python unittest cases after the backend-pin correction. These are offline checks, not99independent live tests. Current logs and exact source fingerprints are under packaging/r3-kafka-tls-probe/evidence/backend-pin-fix/; prior behavioral receipts remain historical. Main coverage includes real PKIX/name behavior, typed false-positive exclusions, normalized errors, control pairing, leaf/trust drift, profile/source gates, redaction, output/deadline enforcement, real resistant/descendant processes and actual first-phase SIGTERM.

Temporary profiles are armed only inside isolated local fixtures; shipped profiles and Job manifests remain disabled/suspended. Test classes, drivers and synthetic keys are never mounted into the proposed Jobs. The final-deadline/evidence-failure tests intentionally require nonzero exit and normalized nonpassing stdout even if a provisional result file was written earlier. Consumers must require matching exported channels plus normal timely exit, never a file alone.
