# Kafka as a Service on OpenShift

A team requests a stream through reviewed Git configuration. The platform supplies the topic, producer/consumer identities, access rules, quotas, schema service and operational visibility. Application teams use a documented connection contract and own their event semantics and processing.

**Start with the [solution blueprint and tenant journey](blueprint/README.md).** Its [sandbox reference bundle](blueprint/sandbox-service/) contains26 service resources and no test Jobs, evidence collectors or builds. It is an offline reference export, not a newly deployed or registered Application. Existing pinned Applications continue to own the running resources.

```mermaid
flowchart LR
  Team[Application team] -->|stream request in YAML| Git[Git review]
  Git -->|owner-approved manual sync| Argo[Argo CD]
  Argo --> Operator[Streams operator]
  Operator --> Kafka[Kafka topics / users / quotas]
  Orders[Orders producer] -->|TLS + SCRAM events| Kafka
  Kafka -->|events + group offsets| Warehouse[Warehouse consumer]
  Orders -. schema/version .-> Registry[Apicurio Registry]
  Warehouse -. schema/version .-> Registry
  IdP[Keycloak] -. login + Registry roles .-> Registry
  Ops[Platform operations] -->|health / capacity / recovery| Kafka
```

The Orders/Warehouse labels explain the intended application flow. Their schema-aware joined example is not yet a delivered workload. Current tenant resources and scoped client integration are implemented; synthetic qualification is separate.

## What belongs to the solution

| Part | Purpose |
|---|---|
| [Blueprint](blueprint/README.md) | Whole system, tenant journey, operating contract and component ownership |
| [Reference service manifests](blueprint/sandbox-service/kustomization.yaml) | Curated Kafka, tenants, Registry/PostgreSQL and broker monitoring; operator/identity/trust prerequisites documented |
| `platform/`, `tenants/`, `environments/`, `gitops/` | Existing deployment sources and manual GitOps governance; pins remain unchanged |
| [Login guide](docs/sandbox-login-guide.md) | Sandbox service access and credential references |
| [Current delivery plan](docs/delivery-plan-2026-12-03.md) | Finite work remaining for the selected sandbox handover |

## Qualification and current limits

Qualification code and receipts live under `tests/`, `packaging/` and `qualification/`; they are engineering evidence, not tenant-facing service features. [Current status](qualification/r3/current-delivery-status.json) separates raw auditor results, combined assessments and outstanding qualification. [R3-05 verdict index](qualification/r3/r3-05/README.md) explicitly retains raw INCONCLUSIVE results alongside the later scoped combined-review PASS.

- [R3-07 controlled follower recovery passed](docs/r3-07-controlled-recovery-result-2026-12-03.md): one restart,34/34 records reconciled, zero final lag,155 seconds including stability. Broader restart/storage qualification remains open; no next run is armed.
- R3-08 continuity is **suspended by the owner** for the sandbox and deferred to the real environment. No24-hour PASS is claimed and no daily run is armed.
- [R3-09 scoped sandbox handover is owner-accepted](docs/r3-09-sandbox-handover-2026-12-03.md), with A1–A7 limitations. Production acceptance remains open; R3-08 stays suspended and no new test is queued.

The sandbox profile is shared Kafka4.2.0 on Streams operator3.2.1-10 with RF2/minISR2, six-hour retention and TLS/SCRAM. It is not a production2TB/20TB capacity qualification. Target storage is VSAN with ODF migration planned; the sandbox uses gp3/EBS. See the blueprint for target adaptation and remaining scope.

Previous chronological front-page content is preserved in [the December3 archive](docs/archive/repository-readme-before-reset-2026-12-03.md). No historical evidence is removed and no cluster resources are deleted by this documentation change.
