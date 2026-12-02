# Sandbox presentation and remaining qualification

December 1, 2026. The owner reports the sandbox down until morning. **The selected shared sandbox launch is complete; full service qualification is not.** Today's offline work makes no current live-health claim and arms no workload. All original/new client Jobs retain their recorded suspension. Deletion and external notifications remain disabled.

## The service in plain language

KaaS gives application teams a managed place to publish events and logs. Several applications can consume the same stream independently. The platform team supplies Kafka and its storage/security/operational configuration, plus controlled topic/user onboarding, schemas, identity for service UIs and monitoring. Teams use standard Kafka client libraries and receive approved connection details. The current self-service mechanism is a declarative Git request with owner review/manual ArgoCD sync, not a custom portal.

Illustrative use case: several services publish operational events to a tenant topic. Security analytics, operational search and an archive consumer each use their own consumer group. One consumer can pause and catch up while records remain inside retention. Six-hour Kafka retention is not a long-term archive or a no-loss guarantee for arbitrary outages/lag. An application must implement its agreed ACK/replay/processing contract.

Supporting services may run in the same OpenShift cluster while remaining outside Kafka's infrastructure boundary. Registry browser login uses Keycloak. Kafka client authentication currently uses TLS/SCRAM; Kafka OAuth/SSO is not inferred. Schema Registry policies help clients that use the schema contract; arbitrary Kafka bytes are not transparently validated by the Registry.

## Consolidated result and next action

| Area | Current evidence | Next action |
| --- | --- | --- |
| Tenant provisioning / R1 and R2 | Shared tenants deployed; bounded client path qualified | Present existing evidence; no repeat |
| R3-01/02 security and authority | Owner-only contract, nine scoped runtime security cases, read-only credential boundary | Preserve scope; hostile Kubernetes tenant isolation not claimed |
| R3-03 monitoring | Persistent collection and nine dashboard expressions verified | Broader response acceptance belongs in release; email remains deferred |
| R3-04 payload | Four-topic selected up-to2MiB path passed, zero final lag | Present recorded result;10M/production workloads separate |
| R3-05 quotas/fairness | All3983 originals reconciled, Bp95 12ms; original resultpartial | Offline units mismatch explained; typed quota attribution remainsopen. Tomorrow begin with120sread-only metric inventory, not another data test |
| R3-06 Registry | Roles/no-role, schema lifecycle and compatibility qualified for selected scope | Deletion stays disabled |
| R3-07 recovery | Procedures prepared, no controlled restart/no-loss result | Leave execution for tomorrow. Select exact failure scope/window and obtain inherited DEP-PERSIST-01 owner/evidence |
| R3-08 continuity/capacity | Previous owner-stopped run reconciled; no24hPASS | Leave execution for stable online window.24h100MB needs24hours;2TB/20TB need appropriate target/budget |
| R3-09 operations/release | Runbooks, pins, custody and current handoff assembled | Offline consolidation complete for presentation; full signoff awaits selected results/accepted limits |

R3-00 and R3-10/11 are complete for their recorded offline auditor/containment coverage. Runtime failure-path claims remain implementation-specific. Recovery templates include historical references to Gravitino and the old wrapper lacking ACK offsets. Those are superseded for this release: Gravitino is cancelled; the current native runner records ACK offsets. Do not reopen either as a new prerequisite or rewrite historical evidence.

## Tomorrow's order and necessary decisions

1. Refresh read-only post-maintenance health, original Job suspension, quotas, offsets and evidence storage. Retention may have expired old Kafka data overnight; exported durable evidence remains the accounting source. Do not reset offsets or assume maintenance proves recovery/no loss.
2. Check existing typed quota metrics under the disabled bounded inventory. If unavailable, prepare the narrow exposure impact and request approval for any disruptive change. There is no need to rerun passed payload/security/Registry tests.
3. For R3-07, the owner must approve the exact disruptive restart category/method/window. Reuse inherited persistence evidence. RF2/minISR2 may block affected writes during one-replica unavailability; this is not itself record loss.
4. Schedule the final24h100MB run only when the environment has an uninterrupted window and the collector/evidence prerequisites are ready. It cannot finish within a short morning session.
5. R3-09 can accept a clearly bounded sandbox release with explicit exclusions if the owner selects that scope, or retain full qualification open until recovery/continuity evidence arrives. No production or full-SRS acceptance is implied by the presentation.

No approval is required merely to prepare this material offline. The deferred actions are live operations and owner acceptance decisions, not new arbitrary review gates.

## Presentation recommendation

Present a10-minute service walkthrough, not the history of test iterations. Explain the application use case, tenant contract and Git onboarding, then the two architecture layers. Show ArgoCD, Registry/Keycloak and monitoring after readiness returns. While offline, use saved observations or the architecture deck. Keep original Jobs suspended and avoid syncs, schema mutations or data during a UI demonstration.

Lead with: **“We provide a governed Kafka streaming service on OpenShift. Application teams receive approved topics, access and schema contracts; the platform manages infrastructure, change control and operations.”**

The credible current claim is a launched shared sandbox with demonstrated secure client delivery and schema/access controls. Remaining quota attribution, recovery, full continuity and production capacity stay visible. The two production volume alternatives are2TB/day or20TB/day, not additive and not measured by this sandbox.

Presentation source and speaker notes live in the shared workspace under `docs/presentations/kaas-overview-2026-12-01`. No new publication or live execution occurred.
