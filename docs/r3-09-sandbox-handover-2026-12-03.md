# R3-09 — sandbox service handover for owner acceptance

**R3-09 is accepted for the shared sandbox service and reference blueprint, with limitations A1–A7. Production acceptance remains open.**

Candidate evidence/source baseline: [a7285e3](https://github.com/gennady73/kaas-demo/commit/a7285e3387e0a135049cbb9e0220d8aea4c0922f). This review reuses published results. No sandbox access, tests, deployment or resource changes occurred to prepare it. Historical progress/matrices keep their original dates; the [current delivery index](../qualification/r3/current-delivery-status.json) and this scoped handover are the current entry points.

## What is being handed over

A **Git-managed shared streaming service**. An application team requests a stream and permissions as YAML in Git. The authorized owner reviews and manually syncs the pinned change through Argo CD. Streams provisions the Kafka topics/users/ACLs/quotas. The application receives endpoint, trust, credential references, topic/group and schema references through the documented connection contract. Applications publish/consume directly through Kafka. Registry holds agreed event definitions and versions; Keycloak controls Registry login/roles. Current Kafka authentication uses TLS/SCRAM independently of those Registry roles.

The added value above an operator installation is the reviewed tenant configuration, access/quota and connection contracts, schema governance, controlled changes, operational ownership and recorded service qualification. It is an owner-operated sandbox implementation of that service, with explicit work remaining before production use.

Start with the [whole-system blueprint, journey and operating contract](../blueprint/README.md), then its [26-resource service reference](../blueprint/sandbox-service/kustomization.yaml). Keep the current GitOps owners/paths: the reference is not an instruction to bulk-apply a second copy. Tests, collectors and evidence sinks are engineering tools, not the service's tenant interface.

## What the qualification establishes

| Area | Selected result | Boundary |
|---|---|---|
| Client connection and isolation | R2 bounded native integration and selected R3 security checks recorded | Trusted owner harness; no general hostile Kubernetes tenant guarantee |
| Schema governance | Registry admin/writer/reader and no-role behavior, versions and compatibility checked | Deletion remains disabled; applications must actually use the schema contract |
| Payloads | R3-04 passed controls and2MiB values across four topics | No10M or production traffic-capacity claim |
| Quotas/fairness | R3-05 scoped combined assessment passed | Raw auditor remains INCONCLUSIVE; per-principal/per-broker limits are not a global tenant throughput promise |
| Monitoring | Collection and dashboard-only recording expressions verified in saved evidence | External notifications remain disabled; no email/paging acceptance |
| Recovery | One controlled follower restart:34/34 messages, zero lag,155.323s including stability | SamePod/storage; no general infrastructure survival or all-restart qualification |
| Continuity/capacity | R3-08 suspended by owner for the real environment | No24hourPASS and no2TB/20TB production acceptance |

Exact paths, source revision, hashes and verdict qualifications are in the [evidence index](../qualification/r3/r3-09/evidence-index.json). No historical failed attempt or partial/raw verdict has been rewritten.

## Operating handover

| Responsibility | Agreed owner / behavior |
|---|---|
| Service owner, change approver, primary responder, evidence custodian | **gunger**, owner-led sandbox; no backup selected |
| Configuration changes | Reviewed Git change, pinned source, authorized manual sync. No automatic sync/prune/force/replace or ownership migration is enabled by acceptance. |
| Application semantics | Producer and consumer/domain owners agree fields, meaning and compatible versions; architecture/governance supports standards. Operations owns service fit, not business semantics. |
| Delivery and replay | Application handles ambiguous ACKs, retries/reconnects and idempotency; process durably before committing. Six-hour retention requires lag+outage+catch-up planning and is not an archive/no-loss guarantee. |
| Replication and recovery | SelectedRF2/minISR2/acks=all can make writes unavailable while one replica is absent. Three-hour recovery objective is preserved; only the recorded follower-process case has this live evidence. |
| Monitoring/escalation | Use existing dashboards/health/lag and the [incident procedure](operations/incident-and-evidence.md). Owner-led observation; external notifications disabled, email deferred, no staffed24x7SLA. |
| Evidence | Seven-day sandbox evidence policy plus exported shared-workspace copy. Copy is not a separate failure-domain backup. No cleanup/deletion is authorized. |
| Rollback/upgrade | Freeze promotion and preserve evidence on unexpected state. Use the [release runbook](operations/release-runbook.md) for reviewed config revert/manual sync; data expiry, binary/metadata upgrades and storage changes need their own supported plan and authority. |
| Current stop state | Last R3-07 saved closeout: three healthy brokers,0active Jobs,51pre-existing Jobs preserved, four new terminal Jobs held. All client Jobs remain required suspended; no new live query in this handover. |

Credentials and access URLs are documented in the [login guide](sandbox-login-guide.md); credentials do not belong in Git or handover evidence. Broker/client image identities and target mappings remain in the referenced execution/source receipts. Monitoring24hretention/4PVC24GiB and evidence7daychoices are the accepted sandbox selections, not a new allocation here.

## Limitations carried into acceptance

The [owner acceptance record](../qualification/r3/r3-09/acceptance.json) lists A1–A7 explicitly. In practical terms:

- Inherited **DEP-PERSIST-01** storage evidence is still needed for broader durability claims; no duplicate destructive infrastructure campaign is imposed here. Other restart categories remain unqualified.
- Continuity, production2TB/20TBcapacity, targetVSAN→ODF, air-gap adaptation, dedicated tenant mode, external client access and broader security qualification remain real-environment work. The SRS requirements are retained.
- No tenant portal, tenant-scoped Argo delegation, Kafka OAuth or joined schema-aware Orders-to-Warehouse application is claimed. That joined example is the next optional product increment, not another hidden sandbox qualification gate.
- Gravitino is cancelled. Helm and email are deferred. Registry deletion, external notifications and follow-on workloads remain disabled.

The owner explicitly accepted A1–A7 for this sandbox handover. These limitations are accepted scope boundaries, not newly passed tests or waived production requirements. No new technical test is queued by this acceptance.

## Recorded owner decision

> Accept the scoped sandbox handover with A1–A7; production acceptance remains open.

Decision authority: **gunger**, sandbox owner and approver. Acceptance was recorded on December 3, 2026; the machine-readable record includes its recording timestamp. The source/evidence baseline remains **a7285e3**. This handover publication records that decision without changing the qualified source or promoting any historical result.

**Selected sandbox R3-09 is closed.** Full SRS and production release acceptance remain open. R3-08 stays suspended for later execution in the real environment. All client Jobs remain suspended; deletion and external notifications remain disabled. Acceptance authorizes no tests, restarts, deployment, upgrades, cleanup, notifications or budget increases.
