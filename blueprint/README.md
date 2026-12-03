# The KaaS solution blueprint

**The service promise:** an application team requests an approved stream and receives a supported way to publish and consume events. The platform owns Kafka operations and the agreed service limits. The team owns the meaning of events and correct business processing.

This is the current proposed handover structure, based on the implemented shared sandbox. The [26-resource sandbox reference](sandbox-service/kustomization.yaml) makes the reusable service configuration visible in one place. Existing live Applications are unchanged. Target-specific inputs and remaining qualification are explicit below; no production release or new installation is claimed.

## One whole-system view

```mermaid
flowchart TB
  subgraph Change[Service request and change control]
    Developer[Application team] -->|YAML request / pull request| Git[Versioned Git configuration]
    Owner[Authorized platform owner] -->|review + manual sync| Argo[Argo CD]
    Git -->|pinned revision| Argo
    Argo --> Streams[Streams operator]
  end
  subgraph Data[Event delivery]
    Producer[Orders application] -->|TLS / SCRAM / allowed topic| Kafka[Kafka / KRaft / persistent volumes]
    Kafka -->|consumer group / offsets| Consumer[Warehouse application]
    Streams -->|topics / users / ACLs / quotas| Kafka
  end
  subgraph Contract[Event definition and access]
    Producer -. schema ID/version / serialization .-> Registry[Apicurio Registry]
    Consumer -. schema ID/version / deserialization .-> Registry
    Registry --> DB[Registry PostgreSQL]
    Keycloak[Keycloak] -->|OIDC login / Registry roles| Registry
    Keycloak -. sandbox federation .-> OCP[OpenShift SSO]
    OCP -->|current owner group / Argo RBAC| Argo
  end
  Kafka -. metrics .-> Monitoring[Platform monitoring]
  Monitoring --> Operations[Platform owner / runbooks]
```

Events flow directly between applications and Kafka. Git and Argo manage configuration; they do not carry events. Registry stores schemas and versions; schema-aware application code uses them. It does not automatically inspect every arbitrary Kafka payload. Keycloak currently protects Registry access and participates in the inherited sandbox SSO chain. Kafka clients currently authenticate with generated SCRAM credentials and Kafka ACLs, independently of Registry roles. Tenant-scoped Argo visibility and Kafka OAuth remain separate capabilities to implement/qualify, not assumptions implied by SSO.

## A tenant journey in simple words

| Step | What the application team does | What the service supplies | Who owns the decision |
|---|---|---|---|
| 1. Request the stream | Submit a YAML change describing the topic, retention, expected message size/volume, producer and consumer access | Reviewed tenant templates and an explicit capacity/access envelope | Tenant requests; platform owner approves operational fit |
| 2. Agree the event | Orders and Warehouse owners agree what `OrderCreated` means, required fields, identifiers and compatible evolution | Registry, version history and compatibility policy | Application/domain owner is accountable; producer and consumer owners agree semantics. Architecture/data governance joins standards review; operations does not invent business fields. |
| 3. Provision | Review the proposed configuration and await approval | Authorized owner manually syncs the pinned Git change; Streams reconciles topics, users, ACLs and quotas | Platform owner owns deployment authority and rollback |
| 4. Receive connection details | Configure the application using supplied references | Bootstrap endpoint, TLS CA reference, separate credential references, topic, group, schema reference and limits | Platform supplies delivery/trust; team protects its credentials |
| 5. Publish | Orders validates/serializes the event with the agreed schema and handles send outcomes | Authenticated, authorized, quota-limited topic delivery | Producer owns source buffering and ambiguous-send handling |
| 6. Consume | Warehouse checks/deserializes the event, records its business result, then commits its offset | Consumer access and group positions within retained history | Consumer owns processing durability, replay and deduplication |
| 7. Operate/change | Request quota/schema/retention changes through review; investigate application failures with the platform | Health visibility, controlled changes, incident/recovery procedure and documented limits | Shared operational contract, with clear platform and application responsibilities |

The implemented request form is declarative Kubernetes YAML in the tenant source directories, reviewed in Git. A general web self-service portal is not delivered. Existing client integration and raw-message/schema-service checks do not yet constitute a joined Orders-to-Warehouse demonstration; that small example is a separate visible increment after the recovery work.

### What the developer receives

A handoff document plus mounted/approved Secret and CA references; no password in Git. For the present sandbox tenant-A path the shape is:

```yaml
stream: kaas-sbx-a-events
bootstrapServers: kaas-dev-kafka-bootstrap.kaas-kafka.svc:9093
securityProtocol: SASL_SSL
saslMechanism: SCRAM-SHA-512
producerCredentialRef: kaas-sbx-a-producer
consumerCredentialRef: kaas-sbx-a-consumer
consumerGroup: kaas-sbx-a-events-group
caReference: approved application-namespace Kafka CA delivery
schemaReference: agreed Registry artifact and version  # application contract required
retentionHours: 6
maxQualifiedValueBytes: 2097152
```

The credential and trust delivery mechanism must map to the application's namespace/runtime. The schema field is an application-owned contract to fill, not an already delivered Orders artifact. External applications remain in scope, but the current qualified endpoint is internal; an outside-cluster route/listener/network/trust contract still needs target-environment implementation.

## The operating contract

| Subject | Platform responsibility | Application responsibility | Current sandbox boundary |
|---|---|---|---|
| Changes | Review/pin/sync permitted configuration; preserve access and resource limits | Use Git requests; do not create ungoverned topics or change cluster policy | Manual authorized sync; automatic topic creation disabled |
| Identity | Issue scoped Kafka identities and trust references; map Registry/Argo permissions separately | Protect credentials; use its assigned producer/consumer roles | TLS/SCRAM Kafka; Keycloak Registry roles; current Argo owner access |
| Data contract | Make Registry and compatibility controls available | Own schema meaning, version adoption and serialization | Registry roles/lifecycle/compatibility checked separately; joined business example pending |
| Ingestion | Provide the qualified payload/quotas/topology envelope and monitor pressure | Stay within it; buffer and handle errors/ambiguous sends | Up to2MiB value path checked; user-only producer64KiB/s and consumer256KiB/s in the selected tenant profile; no TB/day claim |
| Retention/replay | Apply selected retention and preserve storage/recovery configuration | Read/process within the retained window and budget pre-lag plus outage/catch-up | Six hours selected; retention is not permanent archive or a no-loss guarantee |
| Durability | Maintain the replication/ISR/acknowledgement contract and recovery procedures | Use ACK outcomes correctly; durably process before commit; make replay safe | RF2/minISR2/acks=all can block affected writes while a replica is unavailable; controlled follower recovery passed; broader failures/storage survival remain unqualified |
| Availability | Observe service health, restore within the selected tested scope and communicate incidents | Handle temporary unavailability and reconnect safely | Three-hour recovery objective; no production SLA asserted |
| Monitoring/support | Operate metrics/runbooks and name the responder/custodian | Supply application lag/error context and contact | Owner-led sandbox; no backup contact; email deferred, external notifications disabled |
| Evidence/release | Preserve outcomes and qualify explicit variants | Accept the stated envelope and application obligations | Seven-day sandbox evidence plus workspace export; R3-08 deferred to real environment; sandbox handover accepted with A1–A7; production acceptance open |

Schemas matter because producer and consumer applications evolve independently. A versioned definition allows both to agree the same fields/types and prevents an incompatible update from silently breaking consumers. Compatibility rules govern schema evolution; schema-aware clients must actually apply that contract when producing/consuming.

## What will be handed over

| Artifact | Purpose |
|---|---|
| `blueprint/sandbox-service/` | Curated, renderable reference service configuration with no qualification Jobs/builds/evidence services |
| `blueprint/resource-catalog.json` | Exact origin commit/path and semantic hash of every exported resource |
| Existing bootstrap/GitOps guides | Operator/namespace prerequisites, pinned registration, permitted sync and disconnected promotion |
| Tenant templates and connection contract | Reviewed request and consumption interface for application teams |
| Operations/recovery guides and scoped results | Ownership, support, monitoring, restoration, limitations and acceptance |

The reference bundle includes Kafka/KRaft with Cruise Control configuration, two sandbox tenants, corrected broker metrics and recording-only health rules, Registry API/UI and its PostgreSQL deployment/persistence. Its26 resources were exported from recorded sources at61fb7ed and rendered locally. It contains no Application registration, Job, CronJob, build, raw Secret value, smoke topic/user or evidence sink/collector.

Prerequisites are existing Streams/Registry/GitOps operators and CRDs, the required namespaces/permissions/SCC allocations, the inherited Keycloak/realm/client-role configuration, approved referenced Secrets/CA delivery and platform monitoring. The realm bootstrap import is deliberately a separate, one-time identity operation; it is not a recurring runtime workload. All prerequisites must be checked before a new installation. Operator versions/manual upgrade controls are preserved; no automatic operator upgrade is proposed.

This exported sandbox profile retains its real namespace names, service/SSO URLs, UID/security-context allocations, gp3 storage and image references. Production adaptation must supply internal Git/image mirrors, target storage/failure domains, namespace security allocations, identity/trust/Secret delivery and capacity settings. The two existing tenants are examples of the current shared mode. Dedicated-per-tenant and target-scale profiles remain requirements for later implementation/qualification; their implementation/qualification is outside this sandbox export.

For local review only:

```sh
oc kustomize blueprint/sandbox-service
```

Do not point a second Argo Application at the existing resources or bulk-apply this bundle over their current owners. Promotion from the historical deployment paths to this clean handover path is a later reviewed GitOps ownership change, not performed here. The catalog makes the intended service resources explicit now without deleting or moving live resources.

## The next short delivery path

1. Completed: [one controlled follower recovery check](../docs/r3-07-controlled-recovery-result-2026-12-03.md),34/34 records reconciled; broader failure/storage claims remain explicit.
2. Completed: [owner accepted the scoped R3-09 handover](../docs/r3-09-sandbox-handover-2026-12-03.md) with A1–A7 and deferred/target-only requirements visible. R3-08 does not block this sandbox demonstration; it is suspended for execution in the real environment.
3. Prepare one visible Orders-to-Warehouse example using the same request, connection and schema contract. Show the developer journey and one operational view; keep qualification receipts in the engineering appendix.

No new presentation, deployment or live run is created by this blueprint. Historical evidence remains accessible under qualification and the archived chronological README.
