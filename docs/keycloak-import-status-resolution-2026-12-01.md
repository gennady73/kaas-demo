# Keycloak realm-import status resolution — December 1, 2026

**RESOLVED:** `keycloak/kaas-c5-poc-import` now reports `Done=True`, `Started=False`, `HasErrors=False`. The installed operator reconciled its retained completed Job after one metadata annotation. The realm was not recreated; no user, credential, import specification or CR status was edited by this correction. No test or Kafka protocol request was made.

## Boundary, cause and acceptance

The scope was the stale bootstrap-status warning, preserving the existing realm/users/credentials and all four suspended R2 client Jobs. The earlier status contained a ten-second Kubernetes API timeout reading the Keycloak StatefulSet; its original owner-matched Job had already completed on November 29 at 13:36:29 UTC. That mismatch was observed, not treated as evidence of a failed import. The underlying historical API-timeout cause remains unknown.

Acceptance: the operator itself records successful completion; original import/Job identity and specification persist, with no reimport, Pod replacement/restart, user or credential write, deletion or client execution. Live checks met that scope. This does not provide broader recovery, capacity or production-release acceptance.

## Exact installed behavior and correction

Inspected the application and SDK bytecode copied from the running operator image, without executing those classes locally. Installed operator: `26.4.18.redhat-00001`, SDK `5.1.5.redhat-00001`; image digest `sha256:53fbc2af0f7b25d5c27e8ca2aed1a27d7904f16b0549bbf5bf6cfabb106c3dc9`. The owned secondary Job watch maps updates to the import controller. Its existing Job dependent implements Creator, not Updater; a succeeded Job yields Done status. The Secret dependent also participates in reconciliation, so Secret version preservation was checked rather than assumed.

One JSON patch on the **existing completed bootstrap Job** added only `metadata.annotations["kaas.example.com/status-refresh-requested-at"]`. Optimistic UID/resourceVersion/succeeded tests guarded the write. No primary spec/status patch, Job-template edit, restart, deletion or new import was used. Within 2.51 seconds of the recorded change intent, readback showed the successful conditions; later verification confirmed them. This narrowly inspected refresh is not a general instruction to annotate arbitrary failed imports.

The [Red Hat 26.4 Operator Guide](https://docs.redhat.com/en/documentation/red_hat_build_of_keycloak/26.4/html-single/operator_guide/operator_guide) describes RealmImport as realm creation rather than ongoing realm/user reconciliation. Its deletion-based cleanup was not used. Exact installed bytecode, not upstream-main assumptions, supports this correction. Source identities and disassembly are saved in the evidence directory; binary JARs remain outside the repository.

## Preservation and limits

- Original RealmImport UID, generation and full spec unchanged; original bootstrap Job UID, generation, full spec and completion status unchanged. Only its metadata annotation/resourceVersion changed.
- Keycloak/StatefulSet identities and specs unchanged and Ready; all Keycloak-namespace Pod UIDs/start times/restart counts unchanged. No import rerun or Pod restart.
- All 21 named qualification Jobs, including all four R2 client Jobs, retained exact UID/resourceVersion, `suspend=true` and zero active Pods.
- Secret names/UIDs were unchanged in four namespaces. Realm, Registry and Kafka/client application Secret resourceVersions were unchanged. No Secret data or credential hashes were requested, saved or exported; no Secret write or Keycloak Admin/realm endpoint request was made.
- The initial strict all-Secret-version assertion stopped verification: five existing `kaas-demo` ServiceAccount dockercfg Secrets changed versions. Read-only metadata inspection records Apply entries from OpenShift's `image-pull-secret-controller` during the interval. These platform-managed image-pull Secret changes are documented separately; their content equality is **not** asserted. The correction made no Secret writes. The failed strict comparison is retained alongside final scoped verification.
- Deletion remains disabled. No tests, new workloads, Kafka protocol requests/topic data or notifications. No account login tests were repeated. All users' behavior was not revalidated by this status repair.

## Evidence and custody

[Conclusion](../qualification/launch/import-status-resolution-2026-12-01/conclusion.json), [preservation receipt](../qualification/launch/import-status-resolution-2026-12-01/credential-preservation.json), [incidental image-pull Secret metadata](../qualification/launch/import-status-resolution-2026-12-01/incidental-image-pull-Secret-version-changes.json), source inspection, guarded patch receipt, final status and protected-Job comparisons are retained under `qualification/launch/import-status-resolution-2026-12-01/`. Commands were bounded `oc get`, operator-image `find`/`cat`, local `javap` static inspection, metadata-only Secret HTTPS GETs and one guarded Job metadata patch. No unit, behavioral or live probe test was executed.

The memory-only authenticated session was closed after verification. Seven-day minimum evidence custody is recorded in `custody.json`; the shared second copy is `docs/reviews/kaas-c5-import-status-resolution-2026-12-01/`. SHA256 manifests cover saved sanitized evidence, not Secret content. This resolution is included in its owning documentation commit; the prior execution evidence retains its original local/uncommitted custody description. The source baseline is published commit `c1664d90ab91eea69e96077d38b4a069536b5a29`. Historical sealed launch observations remain unchanged. Review is C0 technical verification, not invented independent concurrence.
