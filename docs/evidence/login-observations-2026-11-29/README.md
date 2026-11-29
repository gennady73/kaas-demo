# User login observations —29November2026

The owner reports successful Apicurio Registry logins for all users, currently empty Registry views, new RHBK realm/client entries, and supplies an Argo CD screen for reference. The assistant reviewed the supplied images and deployed configuration locally; it did not repeat logins, retrieve passwords, query the cluster or run tests.

- [Registry screenshot](registry-empty-reader.png): visible c5-reader session;0groups/artifacts/versions and no recent artifacts. Other successful sessions are user-reported, not individually shown.
- [Keycloak screenshot](keycloak-master-clients.png): master-realm account URLs and visible kaas-c5-poc-realm/sso-realm entries. Switch to kaas-c5-poc to inspect the three configured Registry application clients.
- [Argo CD screenshot](argocd-empty-view.png): v3.5.6+c2b1e30 and no visible applications; instance URL and effective account permissions unavailable. Cause remains uninvestigated. This does not override the earlier timestamped API deployment snapshot or prove application deletion.

[Structured observation record and image hashes](observations.json). [Login guide](../../sandbox-login-guide.md).

These are manual authentication/UI observations, not Registry authorization/schema enforcement, Kafka behavior, tenant isolation or full service qualification. No Registry artifact or topic message was created by this documentation task. All four client Jobs were untouched/required suspended; external notifications unchanged/disabled. No passwords/tokens are present in the supplied screenshots.
