# First healthy sandbox deployment —29November2026

**COMPLETE for the selected first-deployment milestone.** Final readiness was observed on29November2026 at13:40UTC (15:40Asia/Jerusalem). No data tests or application-topic messages were run. This is live component/deployment health, not functional, isolation, capacity, recovery or production qualification.

| Component | Observed result |
| --- | --- |
| Kafka |4.2.0, generation3 fully reconciled,3broker Pods Ready |
| Cruise Control | Deployment Available,1Ready Pod; no KafkaRebalance created |
| Keycloak | Existing server Ready; isolated kaas-c5-poc realm import Done; verified-TLS issuer discovery available |
| Schema Registry | Apicurio3.3.4-r1 operator Succeeded/Available; API/UI Ready; Registry CR generation2 Ready |
| Database | Dedicated PostgreSQL16 Available;10Gi gp3-csi PVC Bound; configured JDBC verify-full TLS |
| Routes | Registry API and UI admitted with edge TLS |
| GitOps | ArgoCD Available; all6checked Kafka/tenant/C5Applications Synced/Healthy, automatic sync absent |
| Monitoring | Existing user-workload monitoring5Pods Ready; collection retained |
| Test controls |4existingclientJobs suspended/active0; no AUTH/xk6/smoke/producer/consumer tests |
| Notifications | Main Alertmanager external integration count0; no route/config change or notification send |

Registry UI: https://kaas-c5-registry-ui.apps.ocp.rddgh.sandbox3088.opentlc.com

Registry API: https://kaas-c5-registry-api.apps.ocp.rddgh.sandbox3088.opentlc.com

Keycloak issuer: https://sso.apps.ocp.rddgh.sandbox3088.opentlc.com/realms/kaas-c5-poc

## Login instructions and owner follow-up

See the [Registry UI/Keycloak login guide](sandbox-login-guide.md) and [owner-supplied observations](evidence/login-observations-2026-11-29/README.md). The owner subsequently reported successful Registry logins for all users and empty views; the visible Registry image shows c5-reader. This manual follow-up does not change the original no-tests deployment record or qualify authorization/schema/Kafka behavior. The supplied empty Argo CD view is recorded without assuming an instance, RBAC cause or resource loss.

## What changed

Installed only the initial pinned Apicurio3.3.4-r1 plan after inspecting its current unpacked bundle CSV and exact operator digest. The matching retained CRD was preserved/adopted by OLM without deletion. No Kafka/GitOps/Keycloak upgrades were approved. New registry namespace, manual source-pinned Applications/RBAC, isolated database, verified public issuer-CA truststore and namespace-local credentials were provisioned. Existing Keycloak master/sso/OpenShift OAuth and Kafka SCRAM/simpleACL configurations were preserved.

Imported realm kaas-c5-poc, clients c5-registry-api/c5-registry-ui/c5-registry-publisher and roles sr-admin/sr-developer/sr-readonly, with initial c5-admin/writer/reader/denied fixture accounts. This is configuration evidence from the successful import and issuer discovery; no account login/token/permission test was performed. Administrative password references remain in keycloak/kaas-c5-realm-bootstrap; registry DB and OIDC trust Secrets stay inkaas-c5-registry. No passwords, tokens, private keys or credential hashes are in this result. Registry SSO does not change the Kafka listener to OAuth.

Cruise Control was enabled through GitOps sourcea6abc438f42d4b23476b9e7fd16f253217b19406. The broker rollout completed with all3Ready and aReadyCruiseControlPod; no rebalance or application-data workload was started. Normal broker metadata/component telemetry, including Cruise Control internal metrics, remains ordinary service operation.

## Startup errors fixed during deployment

1. Keycloak's import job exceeded its initial512Mi memory limit. Only the newly created isolated import was recreated with250mCPU/512Mi requests and1CPU/2Gi transient limits. The same bootstrap Secret/realm was retained; import completed. Existing Keycloak/database/other realms were not recreated.
2. Registry UI startup could not rewrite its image-ownedindex.html under the arbitrary OpenShift UID. A small init container using the exact same UI image now copies assets into a128Mi emptyDir, mounted writable for configuration. The new UI logs show Config Complete/Nginx started with the permission error gone. All new registry Pods are admitted asrestricted-v2; no root/anyuid permission was added.
3. The API was reconciled once after the realm became available so its OIDC configuration initialized without the earlier realm-not-found startup warning. The finalAPI/UI source is2c61b31f717f64a37ff284c091607c6e6f11b2e7 atdeployment/first-healthy-2026-11-27/registry. Vendor unrecognized/deprecated configuration warnings remain informational; deployment and OIDC discovery are healthy. User login/schema/API authorization behavior remains untested as requested.

## Reproducibility and source pins

- Kafka Application:a6abc438f42d4b23476b9e7fd16f253217b19406.
- Registry Application:2c61b31f717f64a37ff284c091607c6e6f11b2e7, registry/ subdirectory below this package.
- Registry operator/database Applications:d8dac192d30a98c1ad7c3a1e9c077b8dea85c248.
- Tenant Applications:3211df93ae40d7d6f47c6334966ae6d1f658fee7.
- Realm import: administrator-applied realm.yaml here, with documented transient-memory correction. No broad Argo realm-import grant was introduced.

registration.yaml is the initial namespace/project/manual-Application bootstrap. registry-startup-correction-sync receipt and final-summary record the later authoritative registry source/path; do not use the bootstrap's older pin to roll back the UI fix. Existing Applications were manually synced without pruning. No active test/soak package or AUTH candidate was enabled. Gravitino is cancelled, with no new catalog requirement.

See ../deployment/first-healthy-2026-11-27/evidence-2026-11-29/final-summary.json and linked sanitized receipts for actual status/generation/image/pin/PVC/Route/security observations. Discovery/login checks in the executed scripts are administration and installed readiness checks; no qualification test suite ran. Credentials were handled in a memory-only verified-TLS session (now closed) and persisted only as intended namespace-local Kubernetes Secrets. No recurring automation was created.

The deployment is ready for user inspection. Further tests require a subsequent explicit instruction. No additional preparation/review campaign is imposed by this result.
