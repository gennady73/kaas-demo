# TLS probe offline behavioral tests

**Passed:22Java assertions and42Python tests. No live tests or Kafka data.** [Detailed evidence and limitations](../packaging/r3-kafka-tls-probe/behavioral-review.md).

Real loopback TLS fixtures establish correct-CA/name controls, typed unrelated-CA rejection and native hostname rejection after valid-chain verification. Algorithm constraints, spoofed error messages and invalid certificate/SAN cases cannot substitute for intended-layer evidence. Supervisor tests cover pairing/drift/gates, redaction, output limits, deadlines, late success, evidence failures and real process-group/signal containment.

The only functional-source refactoring exposes package-private methods to the local test class; production endpoint, verification settings and CLI stay fixed. A missing checked-exception declaration on that new seam was corrected before the Java behavioral run. Source locks and disabled ConfigMap copies now bind the exact tested sources; tests and synthetic private fixtures are not deployed.

Deployment/execution/deletion remain disabled, all four original client Jobs plus the completed AUTH Job untouched. No cluster or external network access occurred; Java TLS uses127.0.0.1 only and Python children are local. KCA/KHOST live qualification is still pending; the existing11-item security/payload/quota remainder is unchanged. Results are local and not committed/pushed in this task.
