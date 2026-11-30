# Registry no-role permissions resolved; deletion policy diagnosed

2026-11-30: **c5-denied now completes login, and all eight bounded Registry permission checks were denied with403.** Admin positive controls and unchanged-resource readbacks passed. R3-REG-01 is closed for this scope.

Completed the account's normal Keycloak VERIFY_PROFILE form with synthetic names and an example.invalid email. Kept its existing password, zero Registry roles and all authentication policies. The desired creation-only realm fixture now includes the same profile values for future imports; no RealmImport sync/apply occurred.

Deletion405 is explained by the live Registry configuration: group, artifact and artifact-version deletion are each disabled. Primary v3 source defaults these features off and returns405 when disabled. This is not a missing administrator grant. Configuration was read only and remains unchanged.

R3-REG-02's technical cause is resolved; deletion-enabled lifecycle/cleanup is still not tested. The two original disposable artifacts (three versions across two groups) remain stored. The owner explicitly selected keeping deletion disabled in the publication request. The retained fixtures therefore remain stored; deletion-enabled lifecycle and cleanup are outside this accepted scope. No global policy was relaxed.

[Sanitized receipts, source provenance and detailed outcome](../qualification/r3/r3-06/denied-delete-followup-2026-11-30/README.md). Eighteen passing assertions include eight explicit no-role denials;46HTTPrequests total. All four client Jobs were freshly verified suspended/active0 with unchanged resourceVersions. No Kafka topic data, Kubernetes writes, new workloads or notification changes occurred. This is scoped Registry acceptance, not completion of broader R3 production qualification. Publication of the scoped source, evidence and documentation is authorized; it does not sync or apply cluster resources.

This report supersedes the no-role blocker and deletion-cause uncertainty in the [initial results](registry-role-schema-validation-2026-11-30.md); historical receipts remain unchanged.
