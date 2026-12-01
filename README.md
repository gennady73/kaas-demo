# KaaS demo

**R3-04 payload qualification:** [selected sandbox path passed](docs/r3-04-qualified-2026-12-01.md): four topics, four 2 MiB values plus four controls, 8/8 ACK/receipt/commit, zero lag, about 34 seconds. The matching runtime, regression tests and sanitized evidence are included in this follow-up publication. All client Jobs remain suspended; canonical profiles stay disabled. No tests or cluster changes accompany publication.

## Current sandbox launch — December 1, 2026

**The selected shared sandbox is deployed and running.** Kafka and tenants, Cruise Control, Registry API/UI with PostgreSQL, Keycloak Registry SSO, Argo CD and monitoring collection are present. Latest postmaintenance checks confirm Kafka/tenants, inspected service Pods and storage Ready, with eleven manual Applications Synced/Healthy including the [dashboard recordings](docs/r3-dashboard-activation-2026-12-01.md). Earlier detailed inventory snapshots remain historical.

The historical Keycloak RealmImport API-timeout warning is [resolved](docs/keycloak-import-status-resolution-2026-12-01.md): the operator reports Done=True/HasErrors=False after a metadata-only refresh of its retained completed Job. The realm/users/credentials were not edited. The [launch handoff](docs/sandbox-launch-handoff-2026-12-01.md) retains the historical exception and its resolution and supplies service URLs, ownership, source pins and the finite work after launch.

[Maintenance-window offline preparation](docs/r3-maintenance-offline-2026-12-01.md) is included with its candidate, tests and saved validation in the owning documentation commit. [Publication/authentication addendum](docs/r3-maintenance-publication-2026-12-01.md) records a later CA-verified admin login and four suspended/active0 client Jobs; no comprehensive postmaintenance health or live-test result is claimed. Earlier maintenance-time receipts retain their original descriptions.

Start with the [login guide](docs/sandbox-login-guide.md) and [separate qualification status](docs/r3-qualification-status-2026-12-01.md). All four client Jobs remain suspended; deletion is disabled and no data case is armed. Full service/production acceptance is separate. Older sections below are historical.


GitOps implementation repository for the KaaS OpenShift development sandbox.

Status verified 2026-11-24: Kafka 4.2.0 dev cluster is Ready. The rebuilt custom xk6 passed the four-topic smoke: 16/16 records including 2 MiB values, within 268 seconds through container completion. See the [custom xk6 build audit and result](docs/xk6-build-and-smoke-2026-11-24.md), [earlier deployment result](docs/kafka-cluster-result-2026-11-23.md), and [historical Java smoke/old-image failure](docs/smoke-test-result-2026-11-23.md). The new image is sandbox-local; the original Docker Hub image is unchanged.

## Guides

- [Current launch state and remaining qualification](docs/sandbox-launch-handoff-2026-12-01.md); [November 29 historical position](docs/project-status-2026-11-29.md).
- [Applied Argo CD owner access and verification](docs/argocd-owner-access-result-2026-11-29.md).

- [Registry UI and Keycloak login guide](docs/sandbox-login-guide.md), including credential retrieval, realm selection and the supplied Argo CD observation.

- [Staged continuity plan](docs/staged-xk6-continuity-plan.md): preparation only; 24-hour/100 MB sandbox continuity before later terabyte-profile finalization, plus existing Argo CD UI URL.

- [Bootstrap guide](docs/bootstrap-guide.md): prerequisites, namespace/project/Application bootstrap, manual sync and exact initial-plan approval, readiness checks and current limits.
- [Git workflow](docs/git-workflow.md): what belongs in each local repository, credential setup, review/push and the separate ArgoCD promotion step.
- [Operator stage result](docs/operator-stage-result-2026-11-22.md): observed installation result and evidence references.

## Layout

| Path | Purpose |
| --- | --- |
| `platform/` | Operator and Kafka infrastructure configuration |
| `tenants/` | GitOps-managed tenant topics and access resources |
| `environments/dev/` | Intended development overlay and ArgoCD source path |
| `gitops/` | ArgoCD project/application definitions and sync controls |
| `tests/dev-smoke/` | Four-topic smoke contract, executed native runner and independent reconciliation |
| `docs/` | Baseline provenance and implementation status |

## Selected baseline

- Red Hat Streams for Apache Kafka operator identifier `3.2.1-10`; selected artifact/digest and broker mapping verified; exact deployed details are in the result report. This is an operator version, not the broker version.
- OpenShift 4.20.18 through 4.21.x. Development sandbox was observed on 4.21.42 with AWS EBS CSI; target storage direction remains VSAN with planned ODF migration.
- Target RF=2 and retention 6 hours. Preserve explicit dev billing/storage differences when implementing overlays.
- Immediate test: four topics, producer/consumer clients, at most 300 seconds total including startup/retry/drain/shutdown; value payload maximum 2 MiB (2,097,152 bytes).
- Proposed small test: four boundary-size records per topic, 16 originals and 12,849,152 original value bytes overall. The JSON is design input, not a runnable configuration.

## Change workflow

Review changes in Git. Only permitted personnel may initiate/authorize ArgoCD synchronization; connecting the repository does not enable automated sync. Install privileged operator/CRD resources separately from tenant changes. Keep test Jobs outside recurring application reconciliation so routine sync cannot accidentally rerun traffic.

GitHub is the selected repository origin. A disconnected target needs an accessible internal Git mirror and controlled promotion of reviewed revisions and image dependencies. Credentials/private keys belong in approved Secret storage, never in this repository.

See [implementation status](docs/implementation-status.md) for the inputs needed to produce deployable manifests.

## Continuity evidence collection

The 24-hour/100 MB sandbox run was owner-stopped on November 25 and reconciled; it is not in progress and is not a 24-hour PASS. See the current [launch handoff](docs/sandbox-launch-handoff-2026-12-01.md) and its saved stop reconciliation. The following run-checkpoint links are historical. See the [run checkpoint](docs/continuity-24h-run-2026-11-24.md) and [collector and one-run monitor guide](tests/continuity/collector/README.md). Publishing this source does not deploy, restart, or rerun the test; the committed stage profiles remain disabled.

Historical November 25: [collector fix, short validation PASS and daily rerun](docs/collector-fix-validation-2026-11-25.md). Earlier daily-run checkpoints are historical.

C7 offline support: [operations/recovery/release guides and templates](docs/operations/README.md), [helpers and regression commands](operations/README.md). These tools do not enable execution or qualify a release.
