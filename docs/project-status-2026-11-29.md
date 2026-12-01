# Project position and remaining work —29November2026

**Historical November29snapshot.** For current launch health, completed Registry/security work and remaining qualification, use the [December 1 launch handoff](sandbox-launch-handoff-2026-12-01.md). Do not treat this older work-left/next-action table as a current execution queue.

**The first healthy shared-sandbox deployment is complete and usable for inspection.** Kafka/tenants, Cruise Control, PostgreSQL-backed Registry API/UI, isolated Keycloak realm, Argo CD and collection-only monitoring are deployed. All9Applications were visibly Healthy/Synced after fixing the owner's SSO group-to-role mapping. Four client Jobs remain suspended; further tests are not authorized now.

## Completed

- R1: controlled shared-tenant resources deployed through manual pinned GitOps.
- R2: the earlier bounded two-tenant client integration completed with16positive deliveries and8negative cases reconciled; preserved evidence remains versioned. It is not necessary to repeat R2 merely to review this deployment.
- First healthy deployment: selected components and prerequisites are Ready/Available; startup memory and UI arbitrary-UID permission problems corrected. Manual Registry logins for all users are owner-reported; the supplied screenshot specifically shows c5-reader with an empty Registry view.
- Argo access: dedicated OpenShift Group kaas-sandbox-argocd-admins, memberadmin only, mapped through the managed CR to role:admin. Default access remains empty; actual UI shows9Applications. No Kubernetes cluster-role grant or Registry-role change was needed.
- R3 preparation: corrected auditor/re-audit, service contracts and offline containment coverage are recorded. The additive AUTH classifier has40passing offline cases and a disabled bounded-run package. These are existing preparation results, not tests run by this publication.

## Work left

| Work package | Concrete remaining acceptance |
| --- | --- |
| Registry/OIDC service behavior —R3-06 | Check the configured administrator/writer/reader/no-role behavior, schema/artifact lifecycle and compatibility rules. Login alone does not verify permissions or schema enforcement. |
| Applicable security boundaries —R3-02 | Execute only selected uncovered denial/control cases, starting with the prepared bounded AUTH case if chosen; reuse passing R2 evidence. Argo visibility is fixed, but broader tenant/Secret/network/authorization qualification is separate. |
| Payload and quotas —R3-04/05 | Verify the selected message-size envelope and bounded tenant fairness/overload behavior. Historical2MiB smoke evidence does not qualify the full workload alternatives. |
| Recovery/no-loss contract —R3-07 | Join Kafka acknowledgement/offset/replay behavior to inherited DEP-PERSIST-01 infrastructure evidence and the3hour recovery target; do not duplicate the other project's entire storage-durability campaign. |
| Continuity/target capacity —R3-08 | Run the agreed low-volume continuity stage when authorized, then qualify2TB or20TB profiles on an appropriate target/budget. Terabyte traffic is not a prerequisite for inspecting this sandbox. |
| Release and handoff —R3-09 | Consolidate configuration-specific evidence, support/rollback/operations records and explicit acceptance limits. Existing runbooks/templates are prepared; this is completion of their live records, not a new documentation framework. |

Production readiness additionally depends on the selected target's exact platform/build, resources, failure domains/storage (current VSAN/planned ODF), and any dedicated-tenant/external-client scope included in that release. Those do not invalidate the completed shared-sandbox deployment. Capacity is not inferred from daily volume or the deployment's current health.

Gravitino is cancelled. Helm evaluation and external email delivery remain deferred; neither blocks this healthy-deployment milestone. No VM/bare-metal Kafka or cluster-interconnection scope is added.

## Next useful action

Inspect the now-visible Applications and Registry UI. When tests are explicitly authorized, the smallest functional increment is a bounded Registry role/schema acceptance check; the prepared AUTH case can follow under its own fixed budget. No broad R2 rerun,24hour test or new deployment-preparation loop is needed first. This note authorizes no execution and introduces no new approval requirement beyond the current explicit no-tests instruction.

[Deployment result](first-healthy-deployment-2026-11-29.md) · [login guide](sandbox-login-guide.md) · [Argo owner-access result](argocd-owner-access-result-2026-11-29.md).
