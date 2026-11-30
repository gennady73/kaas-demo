# Bounded Registry role and schema validation

**Follow-up:** [No-role permissions resolved and deletion policy diagnosed](registry-denied-delete-followup-2026-11-30.md). The original dated results below remain historical.

Result: **PARTIAL PASS**, 2026-11-30. Admin, writer and reader controls and the selected schema lifecycle/compatibility checks passed. Full four-role acceptance remains open for the no-role account. Deletion is unavailable under the effective server policy.

User authorized Registry HTTP validation only. No producer/consumer workloads were run, no Kafka topic data was sent, no Kubernetes resources were changed, and external notifications were untouched. All four protected client Jobs were checked before/after every attempt: suspended, active=0, identical UIDs/resourceVersions. Kafka reported Ready before the main attempt. This does not measure data-plane traffic from unrelated existing components.

## Scope and evidence

Baseline `2d09899aa0ada0f94c852dbcf1d654fcf9a0b4de`; previously observed Registry build 3.3.4.redhat-00007. Existing TLS API, realm `kaas-c5-poc`, public client `c5-registry-ui`, API audience `c5-registry-api`. Credentials were retrieved into RAM from the existing bootstrap Secret, with authorization-code/PKCE S256 login. Password grants stayed disabled. Tokens, passwords, session cookies, authorization codes and login HTML were not saved. Token claims were decoded as a sanity check; the Registry validated presented bearer tokens. No independent review is claimed.

Portable receipts and source: [bounded validation directory](../qualification/r3/r3-06/registry-bounded-2026-11-30/). `summary.json` indexes all attempts; `attempt-05.json` records the main role checks and `result.json` records the completed continuation. Forty unique passing case labels across those two receipts; this is an assertion count, not forty independent tests. The continuation reused the original two groups, avoiding additional schema fixtures.

| Check | Observed result |
|---|---|
| Admin own create/read/update | PASS |
| Admin override updating writer-owned artifact | PASS, 204 |
| Writer own create/read/update and artifact rule management | PASS |
| Writer update/delete of admin-owned artifact in a different owned group | Denied, 403 |
| Reader metadata/content reads | PASS, 200 |
| Reader create/update/delete/rule mutation | Denied, 403 |
| Authenticated no-role permissions | **NOT RUN**: Keycloak requires VERIFY_PROFILE before issuing a token |
| Avro v1 string id → v2 nullable note with default | Accepted, 200 |
| BACKWARD-incompatible id string → int | Rejected, 400 RuleViolationException |
| Invalid Avro type | Rejected, 422 UnprocessableSchemaException |
| Version list and prior content after both rejected candidates | Unchanged; exact parsed schema readback matched v2 |
| Writer deprecates and re-enables v2; reader reads state | PASS, 204/200 |
| Writer/admin artifact deletion; admin group cleanup | Unavailable, 405; artifacts retained and readable |

Two groups were deliberately used because group access is enabled: a group owner may have rights to artifacts owned by others in its group. These results do not prove private schema visibility between tenants. Reader access across the bounded experiment is the selected contract.

## Remaining gaps and retained data

**R3-REG-01:** `c5-denied` is a valid fixture account but reaches Keycloak `VERIFY_PROFILE`; no usable API token was issued. Complete its profile using the normal login process without adding Registry roles, then validate protected reads/writes are denied. Authentication stopping at a required action is not proof of Registry authorization denial. No Keycloak profile, credential, client or role configuration was changed during this task.

**R3-REG-02:** effective deletion requests return 405 even for admin. This confirms unavailable deletion, not an admin authorization failure or its exact configuration origin. The task did not enable deletion. Decide whether this is the intended lifecycle policy; any enablement/cleanup is a separate reviewed change. The retained fixtures are:

- `c0-r3-06-20261130-090210-0550-admin/schema`: one version.
- `c0-r3-06-20261130-090210-0550-writer/schema`: two versions, v2 ENABLED.

Total: two groups, two artifacts, three tiny Avro versions. Descriptions identify their validation purpose and retention reason. No existing user schemas were modified. Global rule types were empty before/final; no global rule mutation was attempted. FULL validity and BACKWARD compatibility were set only on the disposable writer artifact. Invalid content was rejected during schema processing; the separate causal effect of FULL validity was not isolated.

## Execution corrections and boundaries

Local attempts 01–04 stopped before schema writes: module-name collision, missing cookie processor, then required-action handling. Attempt 05 passed the role cases but stopped when the harness expected 409 for incompatibility; installed v3 behavior was typed 400. Attempt 06 stopped when invalid content produced typed 422 rather than 400. Both statuses match the primary API specification; they are corrected test expectations, not server fixes. Earlier failed expectations remain in the receipts. A final continuation completed the remaining assertions. Deletion attempts were not retried after their unavailability was established beyond the bounded lifecycle observations.

Each invocation is bounded to 900 seconds, 180 HTTP requests and 1 MiB per response, with 20-second HTTP timeouts. The recorded sources prompt for the bearer and are **manually invoked operational tools**, not an automatically enabled test profile; no further execution is authorized by their presence. `resume.py` is specific to these retained artifacts. The source was compiled offline; runtime evidence establishes only the branches actually executed. No Kafka tests, Registry restart, serializer/deserializer integration, HA, production capacity or broader security campaign occurred. R3-06 stays partial.

Primary API contract inspected on 2026-11-30: [Apicurio 3.3.4 OpenAPI](https://github.com/Apicurio/apicurio-registry/blob/3.3.4/common/src/main/resources/META-INF/openapi.json). Receipt records its SHA-256. API defines rule violations as 400 and unprocessable schemas as 422. Existing role contract: [C5 registry package](../governance/c5-registry/README.md).
