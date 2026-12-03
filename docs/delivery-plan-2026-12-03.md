# Deliver a clear KaaS service

The presentation exposed a delivery problem: implementation and verification history had become the repository's main story, while the service interface and handover blueprint were hard to identify. The correction is to organize delivery around the application team's journey and the platform's operating contract.

**The deliverable is a Git-managed streaming service with topic/access/quota provisioning, a connection contract, schema governance and operations.** The [blueprint](../blueprint/README.md) explains it as one system; its26-resource sandbox reference contains the service configuration. Qualification runners and receipts remain engineering evidence in separate folders. The [front page](../README.md) now starts with the service.

## What is already there

Shared Kafka/KRaft/storage, approved tenant topics/users/ACLs/quotas, TLS/SCRAM client integration, Argo manual GitOps control, Registry/PostgreSQL/Keycloak login and schema policies, Cruise Control configuration and monitoring. Payload and scoped boundaries have recorded evidence. R3-05's raw auditor remains INCONCLUSIVE; its newer scoped combined assessment is identified explicitly, not relabeled as an auditor PASS.

No general tenant web portal, production TB/day capacity qualification, dedicated-tenant profile, externally exposed Kafka path or joined schema-aware Orders application is claimed by these components. Those limits belong in the handover rather than being hidden behind a healthy cluster or test count.

## Finish this sandbox increment

| Item | Current disposition | Concrete next action |
|---|---|---|
| R3-07 recovery | **Selected controlled follower-process case PASS**;34/34 records, no missing/corrupt messages,155s including stability | Reuse the [sealed live result](r3-07-controlled-recovery-result-2026-12-03.md) in R3-09; preserve inherited storage/broader-restart limitations. No further live recovery case armed. |
| R3-08 continuity | **SUSPENDED_BY_OWNER**, December3 | No sandbox24-hour run, image build or recurring watch. Preserve profiles/results. Execute continuity/capacity later in the real environment under that environment's operating contract. Not PASS and not removed from requirements. |
| R3-09 handover | **Owner-accepted scoped sandbox handover; closed** | [Accepted handover](r3-09-sandbox-handover-2026-12-03.md), evidence index and A1–A7 limitations recorded. Full SRS/production acceptance remains open; no follow-on execution is authorized. |

R3-08 is removed from the active sandbox execution queue. It must be visible as deferred when R3-09 is decided, not silently waived or made a new reason to repeat completed cases. No test is automatically started by these decisions.

## Make the service visible

For the next stakeholder walkthrough, use one journey: **Orders requests a stream → receives endpoint/trust/identity/topic/group/schema references → publishes OrderCreated → Warehouse processes and commits → operations sees lag/health and owns recovery.** Show configuration excerpts first and one relevant screen only after the audience understands the step. Explain the current shared example and identify incomplete application integration directly.

The next small product increment is one joined schema-aware Orders/Warehouse example using the existing service contract. It should reuse current resources and source-control governance; it does not need a catalogue of qualification screenshots. Define the actual OrderCreated artifact/version and client schema integration before claiming that example works. No new presentation or example workload is created in this change.

## Repository and sandbox presentation

- `blueprint/` is the handover entry: service schematic, tenant journey, operating contract, source catalog and clean reference configuration.
- `platform/`, `environments/` and `gitops/` retain the existing pinned owners while the new reference is reviewed. A later ownership migration must be explicit; this change does not repoint Applications.
- `tests/`, `packaging/`, `qualification/` and historical logs remain engineering material. Do not show retained Failed/Complete qualification Jobs as the product's application inventory.
- A tenant demonstration should open the service-specific view and its own stream/contract. The owner-admin OpenShift console is an operations view containing test history and unrelated platform resources.

No cluster cleanup, namespace move, deletion, credential change, live test or publication occurred. Client Jobs and external notifications remain held. Continuity is suspended, not scheduled overnight. Current machine-readable disposition: [current-delivery-status.json](../qualification/r3/current-delivery-status.json).

**December3 execution update:** The single owner-approved R3-07 case is complete; earlier preparation-only/no-live statements describe the original delivery-plan revision. All original and new client Jobs are held, final active Jobs0; no deletion, notification or R3-08 execution occurred. See the result above.
