# No-role permissions and deletion-policy follow-up

Executed 2026-11-30 against existing sandbox, at published baseline 5ec3daf. User explicitly authorized resolving c5-denied profile and testing its Registry permissions; deletion investigation was read-only. Outcome: **no-role permission checks PASS; deletion cause CONFIRMED; deletion settings unchanged**.

`result.json` is the sanitized live record: 46 HTTP requests including verified-TLS Kubernetes GETs, Keycloak login/profile/code exchange, Registry GETs and denied writes. All 18 case assertions passed, including eight no-role 403 checks. Four protected client Jobs before/after have identical UID/resourceVersion, suspend=true and active=0. Zero Kubernetes writes and zero Kafka requests; no producer/consumer workloads, emails or external notifications initiated. Session closed after a final Job readback.

`c5-denied` had empty email/firstName/lastName fields. Its existing PKCE S256 login was redirected to VERIFY_PROFILE. Submitted only those fields through its normal self-service form: synthetic `c5-denied@example.invalid`, `C5`, `Denied`. The redirect completed the authorization-code flow; returned API-audience bearer had no sr-* roles. No password, role, realm, client or grant-type policy changed; email ownership was not verified and no email was sent. Credentials, tokens, codes, cookies, action URLs and raw login HTML remained in RAM. Registry verified presented tokens; harness claim decode is only a sanity check.

Against the already-existing admin-owned disposable artifact, authenticated no-role metadata/content reads, artifact creation, metadata update, version creation, deletion and rule creation all returned403. Reading admin deletion configuration also returned403. Valid-admin GET controls passed against those exact paths; metadata/content/version/rule readbacks were unchanged and the rejected artifact remained404. No additional schema fixture was created. These are no-role application permissions, not a proof of private tenant-schema isolation.

All three installed-build configuration GETs returned false:

- `apicurio.rest.deletion.group.enabled`
- `apicurio.rest.deletion.artifact.enabled`
- `apicurio.rest.deletion.artifact-version.enabled`

`primary-source.json` records version-specific upstream files/URLs/hashes. `RestConfig` defaults each flag to false; v3 group/artifact deletion explicitly throws NotAllowedException when disabled, matching earlier405. No delete was retried with privileged credentials in this follow-up. Cause is the service feature gate, not missing admin role or an unsupported Route method. Vendor source/binary equivalence is not asserted: primary upstream code plus actual installed-build configuration and earlier live errors corroborate the diagnosis.

**R3-REG-01 closed** for the bounded no-role cases. **R3-REG-02 cause closed**, but deletion-enabled lifecycle/cleanup remains unqualified. Retain two prior groups/two artifacts/three versions. The owner explicitly confirmed keeping deletion disabled in the publication request. No deletion-policy decision remains pending for this bounded scope; enabling deletion and cleanup would be separate work.

The desired creation-only RealmImport fixture now includes these synthetic profile fields. This source correction is included in the publication package, not synced/applied; changing an already completed RealmImport does not update an existing user. The live change was the normal account profile completion described above. Original sealed deployment evidence and historical Registry results were not overwritten.

## Recorded operational sources

`session.py`, `inspect.py`, `validate-permissions.py` preserve the stages used, with only the driver's source path made relative for portability. They are not enabled Jobs or an automated test suite. Do not run them merely to read evidence. The driver reuses the preceding bounded validator's helpers and the coordinating workspace's public API CA. Manual invocation prompts for a bearer in memory, then accepts explicit stage paths on stdin. The permission stage expects the original empty-profile fixture and should stop if run after this completed change. Raw execution sources were not rerun after copying. No further tests are implied.
