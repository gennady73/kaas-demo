# One tenant's journey: Orders publishes, Warehouse consumes

This walkthrough is the main explanation of the KaaS service. The presentation is a visual companion for discussion. Read this document on its own. Each step has its own schematic or table and operating contract. The presenter guide supplies delivery notes and the broader operating-contract checklist.

**Scenario:** the Orders application accepts an order. It publishes an `OrderCreated` event. Warehouse reads that event and starts fulfillment independently of the Orders application.

Orders, Warehouse, `OrderCreated` and the `orders-created` topic below are illustrative. They are not applications or schemas deployed by this document. Current sandbox examples use the existing `kaas-sbx-a` / `kaas-sbx-b` tenant resources and retained `ContinuityRecord` schema fixtures.

## The whole system

```mermaid
flowchart TB
    Team[Orders and Warehouse teams] -->|Request and review| Git[Git: agreed YAML and history]
    Git -->|Owner chooses a revision| Argo[Argo CD: authorized manual sync]
    Argo --> Operators[Operators reconcile resources]
    Operators -->|Topics, accounts and ACLs| Kafka[Kafka: event records]

    Orders[Orders producer] -->|Publish| Kafka
    Kafka -->|Read with an agreed group| Warehouse[Warehouse consumer]

    Person[Developer or schema owner] -->|Sign in| KC[Keycloak: identity and role claims]
    KC -->|Registry identity and roles| Registry[Apicurio: schemas and versions]
    KC -. Proposed tenant groups through an agreed SSO path .-> Argo
    Orders -. Intended schema-aware serialization .-> Registry
    Warehouse -. Intended schema-aware deserialization .-> Registry
    Kafka --> Operations[Service owner and monitoring]
```

The event path goes through Kafka. Git and Argo CD prepare the service configuration. Apicurio holds the definition of the events. Keycloak supplies identity information; the receiving service enforces its own permissions. Operations and the application owners share the responsibility for keeping delivery useful.

**Current versus proposed:** Registry uses Keycloak today. Kafka applications use TLS/SCRAM and Kafka ACLs. Argo CD currently uses OpenShift SSO with an explicit owner-admin mapping. Keycloak-supplied tenant groups and restricted tenant views in Argo CD are proposed, not deployed or verified. The existing OpenShift SSO path would need to carry the correct groups, or an approved direct OIDC path would be needed. Dashed application/Registry links also remain an intended joined integration; the recorded native Kafka delivery tests and Registry validation were separate.

## 1. Orders requests a stream

| Request question | Orders-to-Warehouse example | Agreed by |
|---|---|---|
| What is the stream for? | Tell Warehouse that an order was accepted | Producing and consuming application owners |
| Who uses it? | Orders publishes; Warehouse reads using its own group | Application owners and platform owner |
| What are its limits? | Agree sizes, traffic, retention and processing delay | Application owners and platform owner |
| Who handles changes or trouble? | Named schema owner, application contacts and service responder | Application owners and platform owner |

The Orders developer says: “When an order is accepted, Warehouse needs to hear about it. The event contains an order ID and quantity. Warehouse must resume after a restart.”

Orders and Warehouse describe expected traffic, normal and largest payloads, processing delay, event owners and contacts. The platform owner checks how the request fits the selected service envelope. The developer does not need to install or administer Kafka brokers.

**What the team receives:** a reviewed service description naming the stream, producer, consumers and owners, together with proposed technical settings and known limits.

**Operating contract at this step:** Orders owns the accuracy and meaning of its events. Warehouse owns its processing behavior. The service owner owns provisioning and operating the agreed platform scope. They agree payload/traffic limits, retention, contact routes and change authority. Unknown application peaks remain unknown; daily volume is not a measured peak. Support hours and response commitments need an explicit agreement rather than an assumed 24-hour staffed service.

## 2. Orders and Warehouse agree the event definition

```mermaid
flowchart LR
    Producer[Orders proposes and owns the event] --> Agreement[Shared event agreement]
    Consumer[Warehouse confirms meaning and reader needs] --> Agreement
    Architecture[Architecture reviews applicable standards] --> Agreement
    Agreement --> Registry[Platform provides Registry and policy controls]
```

They agree that `OrderCreated` contains a text `orderId` and an integer `quantity`, including what each field means. For example, they must agree whether quantity means ordered units or remaining units. A type declaration alone cannot resolve that business meaning.

| Participant | Agreement and ownership |
|---|---|
| Orders / producer owner | Proposes the event, owns its definition, names the schema owner and coordinates changes |
| Warehouse and affected consumer owners | Confirm the information and meaning meet their needs, agree supported schema versions and review changes affecting their readers |
| Architecture / data governance, where applicable | Reviews cross-team conventions, standards, sensitive data and governed changes |
| Platform operations | Provides Registry availability, access and configured policy controls |

This is the proposed KaaS responsibility model. A Registry writer account can publish a schema, but that technical permission does not prove that producer/consumer or governance review happened. We have not installed a business-approval workflow by describing one.

**Why the schema matters:** a schema makes field names, types and required values explicit so both applications interpret the event consistently. It is useful before connecting, when configuring serializers/deserializers, and whenever the event evolves.

Later, Orders may propose an optional `deliveryNote`. Registry versions preserve the editions of the definition and the configured compatibility rule helps assess whether readers and writers can continue working together. Compatibility depends on the format, defaults, policy and reader/writer direction. Publishing a version does not automatically update clients or establish that all business meanings remain compatible.

**What the team receives:** the schema owner, Registry group/artifact identifiers, supported version and evolution policy. The schema's own format is separate from Kubernetes YAML: the supplied Registry screen shows an Avro schema expressed as JSON.

**Operating contract at this step:** the producer coordinates affected consumers before changing the event. Architecture reviews the changes that fall within its agreed remit. Operations maintains the service and access controls. The selected policy must match the client upgrade/replay strategy.

## 3. The service request becomes YAML in Git

| Git item | Format | Purpose |
|---|---|---|
| Topic declaration | KafkaTopic YAML | Stream name, partitions, replication and retention |
| Client access declaration | KafkaUser YAML | Authentication, topic/group ACLs and quotas |
| Event agreement | Schema plus readable documentation | Definition, versions, ownership and compatibility policy |
| Secret references | Names/paths only | Refer to secure delivery without publishing passwords |

The tenant bundle contains Kubernetes `KafkaTopic` and `KafkaUser` YAML. The actual sandbox example is [tenant A's resource bundle](../../../environments/sandbox-tenants/a/resources.yaml). An abbreviated illustrative topic declaration is:

```yaml
apiVersion: kafka.strimzi.io/v1
kind: KafkaTopic
metadata:
  name: orders-created
  namespace: kaas-kafka
  labels:
    strimzi.io/cluster: kaas-dev
spec:
  partitions: 1
  replicas: 2
  config:
    retention.ms: 21600000
    min.insync.replicas: 2
```

This is an explanation, not a complete deployable tenant package. Separate `KafkaUser` declarations specify producer/consumer credentials, allowed operations, literal topic/group ACLs and quotas. The non-secret service agreement accompanies those declarations. Git contains neither Kafka event records nor credential values.

**What the team receives:** a reviewable change and an approved revision identifying what will be applied.

**Operating contract at this step:** developers can propose changes. The permitted service owner approves/applies them. A request must include impact and any needed change window. A Git revert changes configuration intent; it cannot restore expired records or reverse every platform change.

## 4. The owner applies the bundle, and the tenant sees its status

```mermaid
flowchart LR
    Git[Reviewed Git revision] --> Owner[Authorized owner approves manual sync]
    Owner --> Argo[Argo CD applies the revision]
    Argo --> Operators[Operators reconcile resources]
    Operators --> Status[Topic and account readiness]
```

An authorized owner manually syncs the selected Git revision in Argo CD. Operators reconcile the topic and account resources. Argo shows whether the deployed bundle matches the selected revision and reports resource health.

![Existing manually synchronized tenant bundle](screens/tenant-provisioning.jpg)

The screenshot shows existing sandbox resources, not the illustrative Orders deployment. The current tenant bundle has two topics and separate producer and consumer roles. Resource readiness does not prove a business application is processing events.

**Proposed tenant view:** a group such as `kaas-orders-viewers` would let the Orders team see only its permitted Argo project and Applications. Keycloak provides group membership; Argo CD enforces the mapping. This example group has not been created.

| Permission plane | Identity information | Who enforces access? |
|---|---|---|
| Registry UI/API, current | Keycloak identity and Registry role claims | Apicurio |
| Argo CD, current | OpenShift SSO and configured owner group mapping | Argo CD RBAC |
| Argo CD tenant visibility, proposed | Tenant groups delivered through the selected SSO path | Argo CD project/application RBAC |
| Kafka applications, current | SCRAM credentials over TLS | Kafka authentication and topic/group ACLs |

**What the team receives:** deployment status for the agreed bundle. Under the proposed model, developers gain visibility without receiving deployment authority.

**Operating contract at this step:** owner-only manual sync remains. Tenant groups should not receive global read/admin defaults. AppProjects also restrict source repositories, destinations and allowed resource kinds; hiding another tenant's Application is not sufficient by itself to establish strong workload isolation. A user who is also an administrator retains that additional access.

## 5. The team finds the agreed schema in Apicurio

```mermaid
flowchart LR
    Person[Developer or schema owner] --> Keycloak[Keycloak authenticates and supplies roles]
    Keycloak --> Registry[Apicurio enforces Registry permissions]
    Registry --> Schema[Permitted definitions and versions]
```

A developer signs in through Keycloak. Apicurio reads the identity/role claims and applies Registry permissions. Writer and reader roles concern Registry resources; they do not grant Kafka publish/consume rights or Argo synchronization rights. Role-based writer/reader permissions alone also do not establish per-tenant artifact isolation.

![Populated Registry catalog supplied by the owner](screens/registry-catalog.png)

The supplied view shows two groups, two artifacts and three versions as `c5-reader`. A group organizes definitions, an artifact identifies a definition, and versions identify its editions.

![Artifact ownership and versions supplied by the owner](screens/registry-artifact-versions.png)

This validation artifact has owner `c5-writer` and versions 1 and 2. The viewer and owner are different roles. These examples show how ownership and evolution become visible.

![Actual schema content supplied by the owner](screens/registry-schema-v2.png)

The displayed Avro `ContinuityRecord` contains required string `id` and nullable string `note` with default `null`. It is a retained validation example, not our illustrative order schema. The v2 view alone does not show whether a field was added or prove compatibility with v1.

**What the team receives:** a discoverable contract and the exact identifiers needed by its chosen serializer/deserializer. A Kafka topic name and a Registry artifact identifier are different; client configuration joins them.

**Operating contract at this step:** the application owners choose the supported schema/version behavior and integration libraries. Registry stores definitions; it does not automatically inspect arbitrary Kafka records. Schema-aware libraries may retrieve and cache definitions, rather than issuing an HTTP lookup for each record. The joined client/Registry flow still needs demonstration in this project.

## 6. The developer receives the connection handoff

The developer needs a usable connection package rather than just a broker address.

Delivery has three parts:

| Part | Form | Developer use |
|---|---|---|
| Service agreement | Readable document with exact resource and contact references | Understand access, limits, event contract and support |
| Non-secret application settings | Client-specific properties, YAML, JSON or references | Configure endpoint, topic/group, authentication and serializer |
| Credentials and trusted CA | Secure delivery, such as namespace-local mounted Secret/ConfigMap files | Authenticate and verify the broker |

The current sandbox harness uses the internal bootstrap endpoint `kaas-dev-kafka-bootstrap.kaas-kafka.svc:9093`, `SASL_SSL`, `SCRAM-SHA-512`, a mounted producer password such as `/credentials/kaas-sbx-a-producer/password`, and public CA file `/credentials/cluster-ca/ca.crt`. These references illustrate the existing harness, not newly issued Orders credentials. The application/library determines the exact configuration keys.

An application outside OpenShift needs a separately configured reachable listener and broker addresses. The internal service name is not an outside-cluster endpoint. A general developer onboarding package/portal has not yet been implemented; the sandbox has concrete configuration and delivery mechanisms to build upon.

**Operating contract at this step:** the handoff names allowed topics/groups, trust settings, secure credential references, rotation/revocation ownership and contact route. Secret values stay out of Git, slides and shared logs. The sandbox delivery is bounded and does not establish automated production secret rotation.

## 7. Orders publishes and Warehouse consumes

```mermaid
flowchart LR
    Orders[Orders uses agreed schema] -->|Serialize and publish| Kafka[Kafka checks producer identity and ACL]
    Kafka -->|Read with consumer identity and group| Warehouse[Warehouse deserializes and processes]
    Warehouse --> Durable[Durably record processing]
    Durable --> Offset[Commit the agreed progress]
```

Orders serializes an event with the agreed schema and sends it to Kafka. An illustrative event value, rather than a schema definition, is:

```json
{"orderId":"ORD-1042","quantity":3}
```

Kafka authenticates the producer and checks its write ACL. Warehouse authenticates with its own consumer credentials, reads the allowed topic using its agreed group and deserializes the event. It records its progress at the agreed durable processing point.

**What each side gains:** Orders can continue independently of Warehouse's immediate processing, within the configured availability, retention and client behavior limits. Warehouse can track its own progress and replay available records according to the agreement.

**Operating contract at this step:** bounded retries, buffering, duplicate handling and offset commits belong to the application integration. Distinguish Kafka acknowledgement, consumer receipt, durable business processing and committed offset. One is not proof of all the others.

For the selected sandbox profile, RF=2/minISR=2 with `acks=all` prevents successful writes with only one in-sync replica. Selected retention is six hours; a long outage plus existing consumer lag and catch-up can exhaust that window. The 2 MiB bounded value scope is different from the 3 MiB protocol ceiling. Configured quotas limit clients but are not a throughput SLA.

## 8. Both sides operate and evolve the stream

| Responsibility | Application teams | Service owner |
|---|---|---|
| Observe | Orders publish failures; Warehouse lag and processing | Kafka and supporting-service health/resources |
| Investigate | Report time, topic/group, symptoms and last progress | Correlate client symptoms with service evidence |
| Recover | Preserve processing state and reconcile business outcomes | Coordinate approved restoration and evidence |
| Change | Agree schema changes with affected applications | Apply reviewed service configuration through GitOps |

Platform operations watches Kafka and supporting-service health/resources. Orders watches publishing failures. Warehouse watches reader progress and durable fulfillment. A CPU graph alone cannot establish end-to-end delivery or complete tenant-metric coverage.

When delivery appears to stop, report topic/group, impact time, symptoms and last known progress without credentials or sensitive event values. Application and service owners investigate, authorize restoration, reconcile records and offsets, and confirm processing before declaring recovery. Avoid routine offset resets or deletion as troubleshooting shortcuts.

When Orders changes an event, it returns to the schema agreement with Warehouse and affected readers. When the service configuration changes, it returns to Git review and authorized manual sync.

**Operating contract at this step:** name the responder, contact route, support hours, change authority, maintenance windows and escalation responsibilities. In this sandbox the user is primary owner/approver/custodian and selected no backup. External notifications remain disabled. Support hours, response commitments and infrastructure/security escalation contacts remain unagreed. The no-loss objective and three-hour recovery target still require qualification with inherited storage-survival evidence; six-hour retention alone does not close them.

## What the service adds

The tenant gets a repeatable way to request a stream, agree an event contract, obtain scoped access, see deployment state and work with an identified operator when something changes or fails. The Kafka operator already reconciles Kafka resources. KaaS joins that foundation to the tenant agreement, schema tools, identity policies and operating process.

## What still needs to be joined for a sandbox demonstration?

The infrastructure pieces exist, and their recorded bounded checks can be reused. The missing demonstration is a single coherent application flow that uses the schema contract and records a business-like outcome. This is smaller than full service or production qualification.

| Part | Existing foundation | Missing for this specific demonstration |
|---|---|---|
| Tenant and Kafka access | Shared kaas-dev, tenant A topic/accounts/group, TLS/SCRAM/ACLs | Bind the illustrative Orders/Warehouse names to exact existing resources and credential references; do not silently rename or reprovision them |
| Event agreement | Registry and recorded role/schema behavior | Prepare an OrderCreated schema, owner, version/policy and artifact identifier; later publication needs separate live authority |
| Schema-aware clients | Existing raw-value native Kafka runner and Registry API/UI | A small producer and consumer that use one agreed Registry serialization/ID convention, schema lookup, Registry API authentication and trust; the current raw-value runner is not evidence of this integration |
| Processing proof | Existing acknowledgement/receipt/offset evidence mechanisms | Durable Warehouse demo receipt joined to orderId, producer acknowledgement and committed offset; a demo receipt does not fulfill a real warehouse order |
| Developer handoff | Existing Kafka endpoint, scoped credential/CA delivery references | One exact non-secret client handoff joining Kafka and Registry settings, schema/version and owners; confirm suitable machine identity/roles rather than reuse a human password |
| Tenant Argo view | Existing Argo Applications and owner access | Only if included in the promised demonstration: implement tenant group delivery and project-scoped view rights with owner-only sync, then separately verify it |

The Keycloak publisher service-account client is already declared in the Registry realm. Its presence is a reuse candidate, not proof that its permissions, secret delivery, token audience and both clients' schema-read needs are ready. Reuse or narrow it only after source review and authorized readiness checks. The intended producer/consumer Registry access must be explicit.

### Smallest proposed next step: prepare one disabled application example offline

Prepare a single demo contract, an Avro OrderCreated schema and minimal producer/consumer source with disabled workload definitions. Reuse tenant A's existing event topic, producer and consumer identities and literal consumer group. Do not add brokers, topics, quota increases or a new Argo login path for the basic event-flow demonstration.

Proposed later run envelope, not current authority: at most three orders, each serialized record no more than 1 KiB, at most 3 KiB of original serialized record values and a total 300-second ceiling. Schema/API traffic, protocol overhead and replication are separate from that value budget. Show the order IDs on the producer acknowledgements and durable Warehouse demo receipts and reconcile the corresponding offsets. Keep existing Jobs suspended and use separately controlled disabled definitions for the example.

The immediate offline output would freeze the exact resource references, schema and wire format, client dependencies, Registry machine-identity/trust delivery, durable receipt format and stop conditions. Review or compile that source only if separately requested; do not run tests or deploy it now. In the later authorized run, stop on authentication/schema/serialization errors, uncertain delivery or a receipt mismatch instead of automatically retrying the demonstration.

Tenant-specific Argo visibility is a separate UI/control-plane addition. Keep it visibly proposed until implemented; it need not block the smallest owner-operated Orders-to-Warehouse data-flow demonstration. A custom portal, a 24-hour run, TB throughput, failure injection and full production qualification are not prerequisites for this small demonstration and remain separate acceptance work.

## Current implementation boundary and references

This is a local explanation and proposed responsibility model, not a new deployment, accepted SLA or successful joined business-application run. Existing bounded Kafka delivery and Registry behavior remain separate evidence. Tenant-specific Argo visibility/group delivery, full quota attribution, recovery/no-loss, continuity/capacity and final release acceptance retain their recorded gaps. Existing Jobs and all deployment settings are untouched.

Source base: demo `73c97ef14a58b954d67ccabd33615bf5ee6bd215`; tenant Git source `f0d4bb7e8059982fd1e4ad0e2b37cdf8bb9ece26`. See the local presenter guide for exact implementation references and evidence limits.

Argo CD supports [Keycloak group claims](https://argo-cd.readthedocs.io/en/stable/operator-manual/user-management/keycloak/) and [RBAC using SSO groups](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/). [AppProject roles and restrictions](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/) provide the corresponding project scope. These official capability references were reviewed on 2 December 2026; they do not verify our proposed tenant mapping in the installed sandbox.
