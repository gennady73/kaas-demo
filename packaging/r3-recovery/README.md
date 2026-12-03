# R3-07 recovery

**Current implementation:** [the recovery driver and phase barriers](driver/README.md) are implemented and validated offline. All live/fault controls remain disabled; no recovery run has occurred. Start there for source, disabled rendering, evidence and execution prerequisites.

The December2 plan in `selection.disabled.json`, `record-contract.json` and `result-template.json` remains the historical proposed scenario and open result template. It is not the current driver's execution configuration; use `driver/profile.disabled.json` and its separately gated approval contract.

`evidence/` preserves the original December2 inherited-persistence/static-preparation records and fingerprint receipt. Those fingerprints describe the published61fb7ed preparation, not every later implementation file. The original README is retained byte-for-byte in `driver/validation/preparation-readme-2026-12-02.md`; the original full preparation also remains available in Git at61fb7ed. No old result is promoted to a live PASS.

For the service itself, start with the [solution blueprint](../../blueprint/README.md). Recovery tools are qualification/operations tooling and are not part of the tenant-facing service resource bundle. R3-08 continuity is suspended for the sandbox by owner direction, with execution deferred to the real environment.
