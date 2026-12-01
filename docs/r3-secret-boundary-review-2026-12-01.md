# SECRET credential/workload boundary review — December 1, 2026

**Read-only review complete; the actual harness and sink policy checks pass for their scope. Broader hostile Kubernetes tenant isolation remains unqualified.** No new decision is needed to retain the already accepted trusted-owner sandbox. This result neither invents a tenant identity nor cancels the broader isolation requirement.

## What was inspected and executed

Baseline `f5fe242bf24aa27322add7c1b04d91067cf752b8`; observed Kubernetes `v1.34.9`. Inspected the current tenant manifests, accepted R3-01 ownership/mount contract, actual ServiceAccounts, workload credential-reference metadata, namespace labels, Role/RoleBinding/ClusterRole/ClusterRoleBinding capabilities, SCCs, ValidatingAdmissionPolicies/bindings and webhook public rules/selectors. No Secret endpoint was queried. Pod/controller API responses were projected to identity/mount/reference metadata; literal environment values, commands and raw annotation payloads were discarded.

| Policy-review scope | Actual result |
|---|---|
| `system:serviceaccount:kaas-demo:kaas-r2-harness` | Expected sensitive API operations denied; nonsecret discovery and exact runner-image access allowed |
| `system:serviceaccount:kaas-demo:kaas-r2-evidence` | Expected sensitive API operations denied; same nonsecret controls allowed |
| Combined workload-account reviews | **194 expected denials + 4 passing nonsecret controls = 198 decisions**, zero unexpected results |
| Trusted controller/broker review | **11 decisions**, all match the installed RBAC inventory; broader intended controller rights remain explicit |

Reviews included general Secret get/list/watch/create/patch/update in kaas-demo and kaas-kafka, **exact named credential references** in both namespaces, Pod create/patch/update and exec/attach/log/port-forward/proxy/ephemeral-container paths, local controller creation/update/patch, named TokenRequest authority, RBAC create/patch/update/bind/escalate, named impersonation and privileged/anyuid/host-access/host-network SCC use. Exact names matter: denial for an unrestricted request alone would not exclude a resourceNames-only grant. Canonical `system:serviceaccounts`, namespace service-account and `system:authenticated` groups were supplied. The two nonsecret positive controls per workload account prevent treating a broken subject/review path as a successful denial.

These are nonpersistent authorization queries, not attempts to perform protected operations. No token was issued and no real credential was stolen or exercised. Authorizer decisions do not run admission or prove every bypass closed. See [Kubernetes 1.34 authorization guidance](https://v1-34.docs.kubernetes.io/docs/reference/access-authn-authz/authorization/) and [service-account identity documentation](https://v1-34.docs.kubernetes.io/docs/reference/access-authn-authz/service-accounts-admin/).

## The actual boundary

1. **Tenant Kafka clients:** deployed tenant bundles contain KafkaTopics and KafkaUsers. Their SCRAM principals/ACLs belong to Kafka; no per-tenant Kubernetes SA/workload-admission contract is defined in these bundles or the reviewed namespace bindings. Registry/Keycloak application roles likewise do not implicitly grant Kubernetes workload authority.
2. **Trusted test harness:** all four suspended R2 client Job templates use `kaas-r2-harness`, explicitly disable API-token mounting, and reference both tenants' four Kafka credential Secrets plus the evidence writer credential. The sink uses its separate SA and writer/owner/TLS credential references. These are operator-owned credential holders. Read-only mounts and API-denied Secret calls do not stop trusted application code from reading the credentials intentionally supplied to it.
3. **Trusted control plane:** the existing Argo controller ClusterRole grants wildcard get/list/watch across resources, including Secrets, and broad RBAC management/SA impersonation. The six Secret policy reviews across the two namespaces confirmed that read authority. User Operator Secret management is also allowed as configured. Broker SA named TLS-Secret get is allowed, while the checked tenant-password Secret get is denied. Narrow AppProjects/provider CR Roles do not remove those broader effective privileges. No controller least-privilege or hostile administrator isolation is claimed, and no grants were changed.

## Admission and workload escalation assessment

Actual `restricted-v2` disallows privileged containers and host network/PID/IPC, but permits Secret/projected volume **types**. That is not a tenant-specific Secret-name or ServiceAccount-name ownership allowlist. The inspected policy specs did not identify a tenant credential-mount/SA-selection ownership rule. Existing platform VAPs/webhook configuration were inventoried; arbitrary webhook implementation, object admission and all bypass paths were not executed or proven absent.

A principal that can create Pods/controllers may gain access to same-namespace mounted credentials or another service account unless applicable controls restrict it. This is why the workload/controller/mount/impersonation review accompanies direct Secret API checks. This inference follows [Kubernetes 1.34 RBAC guidance](https://v1-34.docs.kubernetes.io/docs/concepts/security/rbac-good-practices/), corroborated by the actual mounts and RBAC inventory. SCC volume-type semantics were checked against [OpenShift 4.21 documentation](https://docs.redhat.com/en/documentation/openshift_container_platform/4.21/html-single/authentication_and_authorization/index). No admission/hostile-Pod test or broad bypass-resistance claim is substituted for these observations.

## Disposition and remaining qualification

**Completed now:** the bounded read-only credential/workload authority review for the two actual application SAs; trust/mount/controller/admission inventory; exact-name permission checks and preserved client state. Existing probe-SA reviews are reused as historical evidence rather than rerun.

**Retained limitation:** the full R3-02-SECRET hostile-tenant claim remains OPEN and NOT_CLAIMED for the accepted owner-run sandbox. To broaden it later, the actual tenant Kubernetes identity/namespace and allowed workload/mount/SA-selection/label/admission contract must be selected, with separation from the deliberately multi-credential operator harness. A new dummy SA, another repeat of Kafka authentication, or token automount=false would not close it. This is a conditional future scope input, not a new blocker to keeping the current trusted-owner deployment or completing this review.

Payload and quota/fairness remain the next data-dependent qualification areas. Recovery/no-loss, final continuity/capacity and operational release acceptance remain separate. This review does not waive any SRS requirement or enable another case.

## Preservation, custody and evidence

All **21 named qualification Jobs** remained suspended/active zero with exact UID/resourceVersions unchanged, including all four R2 clients. Existing namespace Role/RoleBinding rules, subjects and resourceVersions were preserved. No resource mutation, sync, deployment, workload start, token mint, Pod exec/log read, server-side dry-run, Secret API read, Kafka protocol/topic data, deletion/prune or external notification. The command guard allowed only read/get/whoami and nonpersistent authorization reviews; the memory-only CA-verified session is closed.

[Sealed capsule](../qualification/r3/r3-02/secret-boundary-review-2026-12-01/), exact shared copy `docs/reviews/r3-secret-boundary-review-2026-12-01/`, artifact receipt `docs/reviews/r3-secret-boundary-review-validation-2026-12-01.json`. Retain through at least 2026-12-08T10:41:40.887950+00:00; no automatic deletion. Shared workspace copy is not an independent failure-domain backup. C0 technical/source/artifact assessment, not independent concurrence or full release acceptance. Results remain local/unpublished.

## Subsequent publication

The owner authorized committing and pushing this read-only review, its sealed sanitized evidence and qualification updates. Acquisition-time local/unpublished labels in the sealed capsule are preserved as historical provenance. Publication does not run tests, access the sandbox, change Job/deletion settings or activate any case. The immutable publication commit and fetched blob verification are recorded in the shared coordinator receipt.
