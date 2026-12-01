# Sandbox launch handoff — December 1, 2026

**The selected shared sandbox is launched and available for owner inspection.** First healthy deployment completed on November 29. A fresh read-only snapshot at **13:00:37 Israel time on December 1** confirms the running services. Application traffic is intentionally held. Full service qualification and production acceptance are separate milestones.

**Status exception resolved later December 1:** [operator-reconciled resolution](keycloak-import-status-resolution-2026-12-01.md) now records `Done=True`, `HasErrors=False`. One metadata annotation refreshed the retained completed bootstrap Job; no realm/user/credential edit, reimport, deletion, restart or test occurred. All four clients remain suspended. The earlier audit below is historical.

## Running services

| Component | Current observed state | Available capability |
|---|---|---|
| Kafka `kaas-dev` | Kafka 4.2.0 Ready; three broker/controller Pods Ready | Internal TLS/SCRAM endpoint; shared tenant resources |
| Tenants A/B | Four KafkaTopics and four KafkaUsers Ready | Two topics and separate producer/consumer principals per tenant |
| Cruise Control | Deployment 1/1 Ready | Managed service running; no rebalance requested |
| Registry API/UI | Ready; Registry generation 2 reconciled | Keycloak login; previously qualified roles, schemas and compatibility |
| Registry PostgreSQL | Deployment 1/1 Ready; 10 GiB PVC Bound | Persistent Registry storage |
| Keycloak | Server Ready; realm discovery HTTP 200 | Isolated `kaas-c5-poc` realm; existing RHBK operator 26.4.18-opr.2 |
| Argo CD | Available; ten KaaS Applications Synced/Healthy | Explicit resource pins; automatic sync off |
| Monitoring | User-workload monitoring Ready; four PVCs/24 GiB Bound | Broker collection; configured 24-hour retention |
| Evidence services | Existing R2 sink and continuity collector Ready | Evidence custody; no active producer/consumer run |
| Client/test controls | All 21 named qualification Jobs suspended/active zero | Includes the four original client Jobs |

The six inspected service namespaces contain **22 Ready, generation-current Deployment/StatefulSet controllers, 27 Ready nonterminal Pods, and 11 Bound PVCs totalling 147 GiB**. This is existing inventory, not additional allocation or a cost estimate. It includes the inherited Keycloak database's 50 GiB PVC. Historical Failed/Complete test Jobs remain as evidence; none is active. No resources were created, restarted or deleted in this refresh.

## Deployed service connections

```mermaid
flowchart LR
  Git["Pinned Git configuration"] --> Argo["Argo CD: manual sync"]
  Argo --> Operator["Streams operator"]
  subgraph Infrastructure["Kafka infrastructure boundary"]
    Kafka["kaas-dev: Kafka / KRaft"] --> Storage["Three persistent broker volumes"]
  end
  Operator --> Kafka
  Cruise["Cruise Control"] --> Kafka
  Monitor["Monitoring collection"] -. scrapes .-> Kafka
  UI["Registry UI"] --> Registry["Registry API"]
  Registry --> DB["Registry PostgreSQL"]
  UI --> SSO["Keycloak: kaas-c5-poc"]
  Registry --> SSO
  Held["Owner client Jobs: suspended"] -. "future permitted TLS/SCRAM use" .-> Kafka
```

These components are in the same OpenShift sandbox. Keycloak, Registry, GitOps and monitoring are supporting services outside the Kafka infrastructure boundary; co-location does not merge their identities or permissions. The dashed client connection is held, not running application traffic.

## Service access

- [Registry UI](https://kaas-c5-registry-ui.apps.ocp.rddgh.sandbox3088.opentlc.com): use the appropriate `c5-admin`, `c5-writer`, `c5-reader` or `c5-denied` account.
- [Keycloak administration](https://sso.apps.ocp.rddgh.sandbox3088.opentlc.com/admin/master/console/): use the stored administrator and select **kaas-c5-poc**. Registry users are not Keycloak administrators.
- [Argo CD Applications](https://openshift-gitops-server-openshift-gitops.apps.ocp.rddgh.sandbox3088.opentlc.com/applications?view=tiles): sign in through OpenShift as the sandbox owner. The owner group mapping is already applied.
- [OpenShift Console](https://console-openshift-console.apps.ocp.rddgh.sandbox3088.opentlc.com): inspect `kaas-kafka`, `kaas-c5-registry`, `keycloak` and `kaas-demo`. Select `kaas-kafka` for broker dashboards under Observe.

The [login guide](sandbox-login-guide.md) contains the permitted credential-retrieval references. No password or token is included here. Registry UI, Argo CD UI and realm discovery each returned HTTP 200 with verified CA/hostname in this refresh. No browser login, role/schema test or hostile probe was repeated. Reuse the [Registry acceptance](registry-role-schema-validation-2026-11-30.md) and [no-role/deletion follow-up](registry-denied-delete-followup-2026-11-30.md); deletion remains disabled.

Kafka bootstrap is `kaas-dev-kafka-bootstrap.kaas-kafka.svc:9093`, using TLS/SCRAM-SHA-512 from permitted in-cluster clients. The listener currently admits the `kaas-demo` and `kaas-kafka` namespaces. Registry SSO does not mean Kafka OAuth is enabled. An external Kafka endpoint and outside-cluster client connectivity are not qualified by this snapshot; public Registry/Argo routes do not expose Kafka.

## Configuration ownership

The owner remains the approver, primary responder and evidence custodian, with no backup selected. Changes follow Git review and an authorized person's manual Argo CD sync. Publishing documentation to `main` **does not redeploy these Applications**: they track explicit resource commits. Do not move them to HEAD merely to display newer documentation.

| Application | Resource commit | Source path |
|---|---|---|
| kaas-c5-operator | `d8dac19` | `governance/c5-registry/rendered/operator` |
| kaas-c5-postgres | `d8dac19` | `governance/c5-registry/rendered/postgres` |
| kaas-c5-registry | `2c61b31` | `deployment/first-healthy-2026-11-27/registry` |
| kaas-demo-kafka | `a6abc43` | `environments/dev/kafka` |
| kaas-demo-monitoring-platform | `5610bfa` | `qualification/r3/r3-03/activation-execution/candidate/platform` |
| kaas-demo-observability | `5610bfa` | `qualification/r3/r3-03/activation-execution/candidate/broker-scrape` |
| kaas-demo-operator | `7542a93` | `environments/dev/operator` |
| kaas-r3-config-observer | `a113d28` | `candidates/r3-admin-observer` |
| kaas-sbx-tenants-a | `3211df9` | `environments/sandbox-tenants/a` |
| kaas-sbx-tenants-b | `3211df9` | `environments/sandbox-tenants/b` |

[The full source index](../qualification/launch/2026-12-01/pinned-source-index.json) records all 40-character pins and destinations. Each saved pin matches the Application's desired and synced revision, and its source tree resolves in local Git. No render, build, sync or upgrade was executed. Observed installed versions include Streams 3.2.1-10, GitOps 1.22.3 and Apicurio 3.3.4-r1; this is not production compatibility certification.

## Keycloak bootstrap status exception

`keycloak/kaas-c5-poc-import` reports `Done=false` and `HasErrors=true`, with a ten-second Kubernetes API timeout reading the existing Keycloak StatefulSet. Its associated Job still has `succeeded=1` and `Complete`, completed at **15:36:29 Israel time on November 29**. The Job's owner UID matches the current import resource. Current Keycloak is Ready, realm discovery returns HTTP 200, and Registry is Ready. The scoped event list was empty. A subsequent bounded operator-log classification identifies the matching named import/StatefulSet ten-second timeout at **09:37:47 Israel time on December 1**. The exact status-transition time, underlying cause and retry behavior remain unverified.

This is an operational status exception alongside a working runtime. It is not evidence that the historical import failed or that the realm is absent. Conversely, current availability does not make the import resource green or revalidate all accounts.

The [Red Hat 26.4 guide](https://docs.redhat.com/en/documentation/red_hat_build_of_keycloak/26.4/html-single/migration_guide/index) describes RealmImport as bootstrap rather than ongoing realm/user/client reconciliation. No annotation trick, status patch, reimport, reset, deletion or operator restart is prescribed as a verified repair. The [read-only audit](../qualification/launch/bootstrap-audit-2026-12-01/) retains the matching completed Job, current CR status and exact installed operator/image versions. No account or credential was changed. The [bounded log and installation-controller supplement](../qualification/launch/bootstrap-log-summary-2026-12-01/) retains sanitized classifications only, with no raw log messages. Its separate first-read metadata also confirms the Streams and GitOps installation controllers are Ready.

Keycloak also reports that its ServiceMonitor is not created while metrics are disabled. Broker collection is present, but full service alert coverage is not qualified. Kafka-namespace live rules are absent in this snapshot, and email delivery remains deferred. These limits remain visible for operational acceptance; no new alert configuration or notification test was run.

## C1–C7 position

| Area | What is complete for this sandbox | Separate remaining scope |
|---|---|---|
| C1 — environment | Platform, storage and current component health recorded | Production storage/resources/support and failure-domain qualification |
| C2 — client integration | Custom xk6 smoke and bounded native R2 passed their recorded scopes | Capable current tenant/evidence path for payload/quota qualification |
| C3 — validation | R2 reconciliation, Registry results and nine scoped security cases | Payload/quota, recovery, final continuity and target capacity |
| C4 — deployment | R1 tenants and ten manual, pinned Applications deployed | Dedicated tenancy and any additional target deployment scope |
| C5 — Registry | API/UI/database, roles, schema compatibility and no-role follow-up | Any additional governance/restore claims selected for release |
| C6 — identity | Registry SSO, Argo owner access, scoped security and read-only authority review | Hostile Kubernetes tenant isolation is not claimed for the trusted owner harness |
| C7 — operations | Runbooks, support/budget/custody records; seven-day workspace export selection | Operational acceptance, actionable monitoring and final release sign-off |

This is C0's consolidation of evidence, not new independent concurrence from those chats. No chat was created or messaged. Gravitino is cancelled; Helm and email remain deferred. No repeat of passed R2, Registry or security checks is needed merely to inspect this deployment.

## Finite work after launch

1. **Payload and quotas:** adapt a capable existing integration for a finite tenant-path run, then measure delivery/size limits and quota/fairness behavior. Existing proposals remain disabled. The 1,000-byte limit belongs to the frozen bounded native R2 runner; it is not a general limit of the user's custom xk6 utility, whose historical smoke already carried 2 MiB values. No new test framework is mandated.
2. **Recovery/no loss:** select the restart scope and join the Kafka acknowledgement/offset evidence to inherited `DEP-PERSIST-01` evidence and the three-hour target. Do not repeat the supplying project's entire storage campaign.
3. **Continuity/capacity:** complete the final low-volume continuity run when selected; qualify 2 TB/20 TB on an appropriate target and budget. Current health does not establish those capacities.
4. **Operations/release:** retain the bootstrap exception, complete applicable monitoring/action/restore evidence and accept the exact release scope. The accepted owner-only sandbox does not require inventing a hostile tenant identity or a new backup choice just to remain launched.

The old 24-hour/100 MB run was **owner-stopped and reconciled**, not left running: 3h 50m 33.743s observed, 16,011 records/16,011,000 original value bytes delivered, and 83,989 planned records unsent. It is not a 24-hour PASS. Cancellation diagnostics remain intact. The [portable saved reconciliation](../qualification/launch/continuity-history/owner-stop-reconciliation-2026-11-25.json) is an exact small copy of the existing record, not a new audit.

## Hold and evidence

All four client Jobs remain suspended, deletion/pruning disabled, and no new qualification case armed. No Secret API read, stored-resource write, sync, workload start/restart, test/probe, Kafka protocol/application-topic data, realm change or external notification occurred in this refresh. Existing service telemetry continues normally.

The [launch snapshot](../qualification/launch/2026-12-01/) and [bootstrap audit](../qualification/launch/bootstrap-audit-2026-12-01/) are sealed with exact shared-workspace copies and seven-day custody. Those copies are not independent failure-domain backups. All three memory-only, CA-verified observation sessions are closed. The authoritative launch disposition retains the exception alongside the runtime health facts.

**SECRET review is published at `6762185`. This launch handoff, sanitized observations and entry-point reconciliation are included in the subsequent documentation publication; its immutable commit and fetched-file verification are recorded in the coordinator receipt. Sealed acquisition-time local/unpublished labels remain historical. Full service/production release is not signed off.**
