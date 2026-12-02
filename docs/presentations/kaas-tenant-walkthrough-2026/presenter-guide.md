# Presenter guide: Orders-to-Warehouse tenant walkthrough

**Recommended format:** use [the standalone walkthrough](tenant-walkthrough.md) as the primary reading document. Use the deck as its visual companion during a meeting. Keeping the explanation outside the slides preserves a readable journey without turning every slide into a page of text. This is a local revision dated 2 December 2026.

For a short meeting, follow slides 1–3, 6–12, 16 and 20–21. Use the supplied Registry screens on slides 13–15 and operating details on slides 4–5 / 17–19 for discussion. The standalone walkthrough uses its own schematics and tables; it does not depend on slide numbering.

## Changes to the explanation

- The same Orders producer and Warehouse consumer appear throughout. Their names and example OrderCreated schema are illustrative, not deployed business workloads.
- Keycloak supplies identity/group/role claims. Apicurio and Argo CD enforce their own permissions. Kafka currently uses TLS/SCRAM and ACLs.
- Argo tenant visibility is proposed: developers view their permitted Applications, request changes through Git, and leave manual sync with the authorized platform owner. Current OpenShift SSO group propagation or an approved direct OIDC path still needs implementation/verification. No global tenant readonly/admin default is proposed.
- Schemas define event structure and versions support controlled evolution. Producer and affected consumers agree the event. Architecture/data governance reviews applicable shared standards; operations supplies Registry service/access/policy controls. Writer access alone does not prove business approval.
- Kubernetes service declarations are YAML. Avro definitions can be JSON. Client configuration is library-specific, while secret and trust delivery are separate secure mechanisms.

## The operating contract to discuss

The contract is the practical agreement that makes a stream usable. It must identify both the application obligations and the platform obligations. The list below expands slides 4–5 and 17–20; unagreed items remain unagreed rather than silently becoming promises.

| Contract area | What the team needs to know | Current boundary / decision still needed |
|---|---|---|
| Purpose and ownership | What events mean, who publishes, who reads, which application and service owners are accountable | A new tenant needs named application contacts; sandbox user is the service owner/approver/custodian |
| Connection and trust | Bootstrap endpoint, network reachability, CA reference, authentication mechanism and supported client settings | Deliver secret references securely; browser Registry credentials are not Kafka credentials |
| Access scope | Exact topic names, consumer-group names, producer/consumer actions and credential rotation/revocation process | Use scoped accounts; Registry roles do not grant Kafka permissions |
| Payload and volume | Value-size definition, serialization overhead, typical and largest messages, expected traffic and quota behavior | Daily volume alone does not define an application peak; agree a supported envelope |
| Replay and retention | How long records remain available and how consumer lag is watched | Selected Kafka retention is six hours; it is not a six-hour business-processing guarantee |
| Event definitions | Producer schema owner, affected-consumer agreement, applicable architecture review, group/artifact IDs, version selection, compatibility policy and client serializer configuration | Registry policy is recorded separately from Kafka delivery; joined client integration remains to demonstrate |
| Monitoring | Platform health/resource checks plus application publish failures, reader progress and durable processing | Do not infer complete tenant or business-metric coverage from the CPU dashboard |
| Support | How to report an issue, named responder, coverage hours, acknowledgement/response expectations and escalation | User is sandbox primary; no backup selected. Support hours/response SLA and infrastructure/security escalation contacts are not agreed. External notifications remain disabled |
| Incidents | Report impact time, topic/group, error, last successful progress and non-sensitive record IDs | Keep credentials and sensitive event values out of the report; preserve uncertainty when evidence is incomplete |
| Recovery | Authority to act, client buffering/retry, replay position and reconciliation before service is declared restored | No-loss objective and three-hour recovery target remain to qualify; inherited storage-survival evidence is separate |
| Changes and maintenance | Git review, authorized approver, impact/window, version pin and recovery/rollback approach | Current tenant sync is manual. A Git revert cannot recreate expired records or reverse every metadata/platform change |
| Acceptance and handoff | Connection/access references, exact stream settings, event contract, owner/support route and known limitations | A new application needs its own reviewed agreement; this presentation is not production acceptance |

### Concrete sandbox example, not a universal service tier

The inspected tenant source at `f0d4bb7e8059982fd1e4ad0e2b37cdf8bb9ece26` declares two topics per tenant, one partition per topic, RF=2, minISR=2, six-hour retention and a 3 MiB Kafka message/batch configuration ceiling. The bounded application-value scope is up to 2 MiB; the protocol ceiling is not the same as the application payload limit. The producer account has `producerByteRate: 65536`; the consumer account has corrected `consumerByteRate: 262144`. These are configured quota fields, not measured throughput commitments or an application-level bandwidth reservation. R3-05 exact quota/fairness attribution remains incomplete.

With RF=2/minISR=2 and `acks=all`, a write cannot succeed with only one in-sync replica. The application needs bounded retry/buffering and an agreed failure response. Do not weaken durability settings as an informal incident workaround.

### If an application reports missing events

1. Identify the topic, consumer group, time window, error symptoms and last successful progress.
2. Distinguish **Kafka acknowledged**, **consumer received**, **application durably processed** and **offset committed**. These are different facts.
3. Investigate access/network, client behavior, Kafka and storage; include Registry when the client uses it.
4. Perform only an approved restoration action. Preserve evidence and last known positions; do not use deletion or offset resets as routine shortcuts.
5. Reconcile accepted/received/processed records and offsets before declaring success. Account for retries and duplicates according to the application's processing contract.

Six-hour retention, a three-hour outage objective, pre-outage lag and catch-up time must be considered together. Retention alone does not prove no loss. Application owners remain responsible for durable processing and committing offsets at the agreed point.

## Explaining the supplied Registry screens

The dashboard shows two groups, two artifacts and three versions, viewed as `c5-reader`. The artifact overview shows AVRO, owner `c5-writer`, and versions 1 and 2. The content screen shows `ContinuityRecord`: required string `id`, nullable string `note`, default `null`. These are retained validation artifacts. Do not describe them as a deployed business application's schema, infer that `note` was added in v2, or claim compatibility from the v2 screen alone. Topic names and Registry artifact IDs are distinct identifiers joined by the client contract.

Use the schematic before these screens: it answers why the Registry exists. The screenshots then make the definition, owner and versions tangible. The Keycloak slide explains identity and permission boundaries instead of displaying an empty login page.

## Slide-by-slide delivery notes

### 1. The Orders-to-Warehouse need

Follow one illustrative tenant: Orders publishes accepted orders and Warehouse reads them to start fulfillment. Neither application is deployed here. The standalone walkthrough is the main reading path; the deck is its visual companion. The operating agreement explains who does what at each step.

### 2. One whole-system map

Use this as the single whole-system map. The top row is the setup path: the team requests a change, Git records the reviewed configuration, Argo CD applies an authorized revision, and operators reconcile resources. The middle row is the event path: application clients publish and read Kafka records directly. Operations observes and supports the service. Registry stores event definitions, and Keycloak signs people into Registry tools. The dashed application-to-Registry link is intended schema-aware integration that still needs end-to-end evidence. The map abstracts supporting-service deployment details; it does not show a new portal or imply that Registry relays Kafka traffic. The application box now names Orders/Warehouse as an illustrative example. Keycloak's proposed Argo tenant-group use is explained separately so it is not mistaken for existing deployed configuration.

### 3. The tenant request

Orders asks for an order-event stream with Warehouse as a reader. The team describes payload size, traffic, processing delay and contacts. They agree access, ownership and support before the platform owner applies a reviewed configuration. Connection uses standard Kafka clients. Follow the same application through the remaining screens.

### 4. Agree the operating contract

The operating contract answers two sets of questions. First: which topics, users, payload sizes, traffic limits, retention and schemas will this application use? Second: who owns each part, how do we ask for help, who approves changes, and how do we recover? This is a proposed onboarding agreement, not a newly accepted production SLA. Support hours, response times and escalation commitments need agreement for the selected release.

### 5. Ownership of platform and application behavior

Distinguish application work from platform work. The application owner defines event meaning and processing behavior, bounds retries and buffering, handles duplicates where required, and reports delivery symptoms. The platform owner supplies resources, access and policy, observes service health and coordinates controlled changes and recovery. Both participate in reconciliation. In the sandbox the user is the primary owner and responder, with no backup selected. Do not describe this as staffed 24-hour support.

### 6. Git and Argo CD

Git and Argo CD do different jobs. Git contains the agreed configuration and its review history. An authorized owner chooses a revision and initiates manual synchronization. Argo CD compares desired and deployed state, applies approved resources, and shows reconciliation status. Operators then manage the relevant resources. Git contains no Kafka event stream or credential values. Reverting a configuration file does not recover expired records or reverse every platform change.

### 7. The Git declaration

The slide now shows editable YAML selected from the actual tenant A declaration at f0d4bb7 rather than GitHub browser chrome. Point to topic name, one partition, replication factor two, six-hour retention, minimum ISR two and the 3 MiB protocol ceiling. The omitted tenant label is a display simplification. The application-value scope remains up to 2 MiB. Existing cleanup.policy delete governs retained-record expiry and does not authorize administrative deletion. Separate KafkaUser objects contain access and quota settings. No new resource is applied.

### 8. The deployed tenant bundle

Point to the root tenant Application and its four children: two KafkaTopic resources and separate producer and consumer KafkaUser resources. Healthy and Synced describe the observed resource state. Automatic sync is off. This screenshot is earlier read-only deployment evidence, not a sync performed while creating the deck. Resource readiness is separate from capacity, recovery and business-application acceptance.

### 9. Proposed tenant permissions

Explain a proposed tenant view: Keycloak group membership supplies identity context and Argo CD enforces project/application permissions. Orders developers would see only their permitted tenant Applications. They can request a Git change but do not receive sync authority. The authorized platform owner retains manual synchronization. Current sandbox Argo uses OpenShift SSO and an owner-admin mapping; tenant group delivery and scoped visibility are not deployed or verified. Do not switch the existing login path just to illustrate the design. Keep defaults minimal and apply project restrictions as well as user RBAC.

### 10. The schema in the event path

Orders creates an event and Warehouse reads it from Kafka. Both must agree the event definition before integrating. Apicurio stores schema definitions and versions. Schema-aware serializers/deserializers may retrieve and cache schemas. Topic/group and Registry artifact identifiers are distinct and the client contract joins them. Dashed links remain intended and unproven end to end in the current native Kafka tests. The Registry is not an inline event relay or automatic validation of arbitrary Kafka bytes.

### 11. Why schemas and versions matter

Use an illustrative OrderCreated schema: orderId is text and quantity is an integer. Producer and consumer agree what these fields mean. Later Orders proposes optional deliveryNote. Schema versions and the configured compatibility rule help assess whether Warehouse can continue reading. Compatibility depends on format, defaults and reader/writer direction, so optional does not automatically mean safe. Changing a key field's type can break readers. Schemas matter before connection, during serialization/deserialization and during evolution. The actual screenshots show retained ContinuityRecord validation artifacts, not this illustrative OrderCreated schema.

### 12. Who agrees and owns the schema

Orders, the producer team, owns the schema and agrees the event contract with Warehouse and other affected consumers. Consumers confirm meaning, required information and supported evolution. Architecture/data governance reviews applicable shared standards, sensitive data and cross-team changes. Platform operations operates the Registry, access and policy configuration. This responsibility model is proposed, not an existing approval gate. Registry writer permission enables a write; it does not prove the business review happened.

### 13. Registry catalog

Use the supplied populated Registry dashboard. It shows two groups, two artifacts and three versions while viewed as c5-reader. Explain a group as an organizing folder, an artifact as a definition, and a version as an edition. The artifact names identify retained validation examples. Catalog counts are not Kafka message counts, and these examples are not yet a business application's production schema.

### 14. Schema ownership and versions

The artifact overview identifies c5-writer as the owner and lists versions one and two. The current viewer is c5-reader, a different role. The team should agree which schema version its clients support and who may evolve that definition. Publishing a schema does not automatically upgrade applications. The deletion-policy text is retained validation metadata; this task does not change or delete anything.

### 15. Schema content

Explain the displayed Avro schema in plain words. ContinuityRecord has a required string identifier named id. The note field can be null or a string, and its default is null. This screen shows the actual event structure, not event instances. It does not by itself prove compatibility with version one; that requires the other version and the applicable rule. The example belongs to the validation namespace.

### 16. Identity and access enforcement

Keycloak supplies identity for people using the Registry. The Registry applies its administrator, writer and reader permissions. Argo CD uses OpenShift SSO; the sandbox's OpenShift identity-provider flow also involves Keycloak, separately from Registry roles. Kafka applications currently use TLS/SCRAM credentials and Kafka ACLs. A Registry browser login does not grant publishing rights, and Kafka OAuth is not claimed. This replaces the earlier blank login image with an explanation of responsibilities. Proposed Keycloak tenant groups for Argo CD are shown separately on slide 9. This slide shows current Registry and Kafka authentication/enforcement responsibilities.

### 17. Monitoring responsibilities

The proposed operating agreement separates what each owner watches. Platform operations watches Kafka and supporting-service health, resource pressure and infrastructure. Application owners watch publishing failures, consumer progress and actual processing. This screenshot is a namespace CPU trend after startup, not a load-capacity result. Full tenant/business metric coverage is not inferred. Agree who responds and how to contact them. External notifications remain disabled in this sandbox.

### 18. Incident response

Walk through a proposed shared response: report the topic, group, impact time and symptoms; investigate with the application and service owners; perform an approved recovery action; then reconcile and confirm before resuming. Keep secrets out of incident reports. Kafka acceptance, consumer receipt and business processing are different checkpoints. Do not promise exactly-once business processing from a Kafka acknowledgement. Response times and escalation need an agreed support contract. No incident or recovery action is executed by this presentation.

### 19. Changes and recovery

Before a planned change, agree application impact, approval, the window and the recovery or rollback approach. During an interruption the application bounds retries and buffering and preserves its last known progress. Service and application owners reconcile accepted records before declaring recovery. The selected Kafka retention is six hours; the recovery objective is three hours and still needs qualification. Existing consumer lag and catch-up time matter. Retention alone does not establish no loss. The inherited storage-survival contract remains a separate evidence dependency.

### 20. The developer handoff

A usable tenant handoff includes connection and trust references, allowed actions, topic/group names, schema identifiers and versions, workload limits, retention and the operating agreement. Some of these already exist for the sandbox, but a new application needs its own reviewed contract. Do not put passwords or tokens into Git or slides. Support hours, response commitments and named infrastructure escalation must not be invented.

### 21. Service value and current scope

Close on the service experience: a stream with known rules, role-specific access, an event contract and an identified support path. Current onboarding is a Git request with owner approval. The remaining joined schema-aware client flow, exact quota attribution, recovery/no-loss, full continuity and target production capacity remain explicit limitations. The owner-run sandbox does not establish hostile Kubernetes tenant isolation, a custom portal, Kafka OAuth or a production SLA. No tests, deployments or publication accompany this local deck revision.

## Source and scope notes for the presenter

Use the shared working SRS and the existing sandbox login, owner-access, Registry validation and C7 operations documents as recorded sources. Local source references are retained in the deck notes. Implementation source base is `73c97ef14a58b954d67ccabd33615bf5ee6bd215`, with deployed tenant resources at `f0d4bb7e8059982fd1e4ad0e2b37cdf8bb9ece26`. The included screenshot files and embedded slide notes retain the image/source context; all three supplied Registry images remain unmodified. Detailed hash manifests and build receipts remain in the coordinating workspace.

Current owner access: [managed Argo access result](../../../docs/argocd-owner-access-result-2026-11-29.md). Actual tenant declarations: [resources.yaml](../../../environments/sandbox-tenants/a/resources.yaml). Registry identities: [sandbox login guide](../../../docs/sandbox-login-guide.md). Credential/CA delivery mechanism: [R2 preparation guide](../../../tests/tenant-r2-preparation/README.md), whose original preparation status is historical and must not override later execution results.

Official Argo capability references, reviewed 2 December 2026: [Keycloak integration](https://argo-cd.readthedocs.io/en/stable/operator-manual/user-management/keycloak/), [RBAC](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/), [projects](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/). These support the proposed approach, not an installed tenant mapping.

Keep the boundaries visible: no custom tenant portal or generic developer delivery package is claimed; the schema-aware business-client path and tenant Argo mapping remain proposed/unproven. Registry reader/writer roles alone do not establish per-tenant artifact isolation. Response/support commitments and full recovery/capacity qualification remain open. The proposed responsibility model is not a newly accepted approval procedure or SLA.

No cluster access, Job changes, tests, deployment, commit or push accompany this local document revision. Existing Jobs retain their last recorded holds because resources are untouched, not because a new live verification was performed. Earlier deck/guide versions remain available.


## Current display revision

Slide 7 contains editable, monospaced YAML selected from the pinned tenant declaration, with the omitted tenant label disclosed in notes. The GitHub screenshot remains archived but is no longer embedded. Visible deck footer dates show only 2026; exact capture/source dates remain in evidence metadata and notes. The existing cleanup.policy setting describes retention expiry, not permission to perform administrative deletion.

The walkthrough now contains its own tables/diagrams at each step. Its final section records what is missing for a complete small application demonstration and proposes an offline, disabled schema-aware producer/consumer example using existing tenant A resources. This is preparation scope only; tenant Argo visibility remains a separate proposed addition and broader service qualification remains open.


Publication includes the selected deck, walkthrough, presenter guide and four images referenced by the walkthrough. Build sources, local review receipts and earlier versions remain in the shared coordinating workspace. The separately generated PDF is not included in Git.
