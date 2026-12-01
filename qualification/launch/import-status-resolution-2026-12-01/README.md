# Retained import-status repair evidence

Result: operator-written Done=True/Started=False/HasErrors=False, original bootstrap Job retained. See `conclusion.json` and the report in `docs/keycloak-import-status-resolution-2026-12-01.md`.

One guarded Job metadata annotation; no realm/user/credential write, reimport, deletion, restart, test or Kafka topic data. All 21 protected Jobs unchanged/suspended, including the four clients. `stage-error.json` preserves the initially failed all-Secret-version comparison; final scoped verification discloses five platform image-pull Secret version changes, whose content was not read. `initial-code-path-read.json` records a harmless failed static file lookup before the correct image path was found. These are not live probe/test failures.

Exact installed application/SDK disassembly and binary identities are retained; JAR binaries, Secret values and credential hashes are excluded. Historical sealed observations are not rewritten. Metadata-only API receipts include names/UIDs/version references. Final authenticated memory session is closed. Seven-day minimum custody and shared second-copy path are recorded in `custody.json`. This new package remains local/uncommitted.
