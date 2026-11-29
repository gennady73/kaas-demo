# First healthy solution deployment — no data tests

**2026-11-29 execution update:** connectivity restored; operator/database/registry deployed and isolated Keycloak import completed. Startup corrections are recorded in startup-corrections.json. Registry application source uses registry/ for writable arbitrary-UID UI assets. Initial registration.yaml is bootstrap-only; subsequent source-pin patches are captured in live execution receipts. No tests or application-topic payloads run.

**User authorized deployment and sandbox Keycloak configuration on2026-11-27. Tests and application-topic payloads remain prohibited.** This is an operational milestone, not R3 qualification or production acceptance. Old no-deployment flags in historical preparation packages describe their original scope; this explicit deployment instruction supersedes those holds only for the selected installation below.

## Selected result

Reuse existing3brokerKafka/tenants, ArgoCD and collection-only monitoring. Deploy the prepared Apicurio3.3.4-r1 operator/API/UI and dedicated PostgreSQL16 TLS database with10Gi gp3-csi PVC. Configure only new Keycloak realm kaas-c5-poc, its registry clients, roles and initial namespace-local credentials on the existing Keycloak server. Preserve master/sso, existing OpenShift login/federation and current Kafka TLS/SCRAM/simpleACL clients. Gravitino is cancelled. Cruise Control is the remaining solution candidate to deploy without starting a rebalance after the installed schema/live profile are available; any broker change remains GitOps-published/manual-sync.

C6 latest chat/handoff was reviewed: the November27 update accepts owner-only R3-01/offline auditor scope and describes remaining security cases. It does not establish a deployed Kafka OAuth/Keycloak authorizer migration. C5's prepared registry realm is the concrete applicable integration; do not break existing Kafka ACLs or OpenShift login while trying to complete unrelated future security qualification.

## Prepared artifacts and order

`intent.json` records deployment authority, source pins, resources, exclusions and health acceptance. C5 operator/postgres/registry/realm YAML copies are byte-exact from published d8dac192d30a98c1ad7c3a1e9c077b8dea85c248. `registration.yaml` retains manual pinned applications and scoped namespace RBAC. It deliberately omits the realm Application: an authorized administrator performs the one-shot Git-versioned realm import without granting the shared Argo controller namespace-admin-level realm-import/Secret authority.

1. Establish current verified-TLS sandbox identity; preserve four suspended client Jobs. Inspect current Keycloak/operator/namespace/collisions and resource availability; reuse existing healthy components rather than reinstalling them.
2. Create the isolated registry namespace/manual Argo projects/apps/RBAC. Generate new distinct registry DB password and realm bootstrap credentials in memory, store only namespace-local Kubernetes Secrets; never reuse the Keycloak DB password or publish secrets.
3. Manually sync pinned operator resources. Review/approve only the initial3.3.4-r1 InstallPlan, preserving unrelated Kafka/GitOps upgrades. Preserve retained CRD/schema/data; inspect stale ownership before any narrowly scoped metadata adoption, never delete a CRD as an installation shortcut.
4. Build registry OIDC trust from the verified public issuer CA chain, not Keycloak private keys; create PKCS12/password Secret in the registry namespace. Invoke the administrator's one-shot isolated realm import. Wait for import completion/Keycloak Ready; no user login/token/permission test.
5. Manually sync PostgreSQL/service-ca configuration; observe PVC Bound and Deployment Available, resolving startup/configuration errors within this isolated deployment. Then sync registry/API/UI/routes and wait for component readiness/admitted Routes/Argo Healthy. Registry-to-database verify-full and IdP trust remain configured; edge TLS/backend HTTP follows the existing PoC design.
6. Enable the selected Cruise Control deployment through a reviewed GitOps Kafka change if absent, using installed CRD fields and a small resource envelope. Observe orderly Kafka rollout and service readiness, without creating KafkaRebalance or generating application records. Ordinary broker internal metadata/telemetry is not an application payload test.
7. Capture final readiness/component versions/source pins/PVC/Routes and verify four client Jobs remain suspended/active0. Keep external alert delivery disabled. Save concrete remaining deployment failures; do not relabel them as qualification tests or claim healthy without observed status.

No xk6, smoke, AUTH, producer/consumer, schema-write, recovery or security probes run in this milestone. Standard installed readiness/liveness checks and configuration/import/database-initialization jobs are required service startup, not user-data tests. No automatic prune or PVC deletion. Existing R1/R2/R3 evidence retained; no baseline tests are repeated.

## Historical2026-11-27 connectivity blocker (superseded)

The first authenticated CLI identity discovery timed out before returning identity or performing any mutation. Two independent direct TCP/TLS connection attempts to the API also timed out before authentication. No credential-expiry claim follows. The user was asked to restore the sandbox or supply its replacement API URL; no additional approval is required for this already authorized deployment. Work must resume from identity discovery when connectivity returns. No resources, realm or Jobs have been changed in this attempt.
