> Resolved: the [owner-access mapping was applied and UI visibility verified](argocd-owner-access-result-2026-11-29.md). The read-only diagnosis below records the preceding configuration.

# Argo CD empty Applications view — read-only diagnosis,29November2026

**CONFIRMED: OpenShift SSO authentication works, but the admin SSO identity has no matching Argo CD RBAC role. All9Applications exist and are Synced/Healthy. No permissions or cluster resources were changed.**

## Evidence

The provided URL matches ArgoCD openshift-gitops/openshift-gitops and its admitted Route. The instance is Available; the server Deployment has an available replica. All9Application objects are in that same namespace. AppProjects have no additional per-user role grants. Application namespace configuration does not explain this view.

The owner signed in through OpenShift in the inspected browser. The visible User Info page reports Usernameadmin, the expected instance/api/dex issuer, and only these groups:

```text
system:authenticated
system:authenticated:oauth
```

The Kubernetes User and group inventory agree: no explicit OpenShift Group contains admin. A direct User/admin ClusterRoleBinding named keycloak-sso-user:admin:cluster-admin grants Kubernetes cluster-admin. A Kubernetes role binding does not add the user to an OpenShift Group or automatically create an Argo CD role mapping.

The operator-managed ArgoCD CR and generated argocd-rbac-cm agree exactly:

```yaml
policy.default: ''
scopes: '[groups]'
policy.csv: |
  g, system:cluster-admins, role:admin
  g, cluster-admins, role:admin
```

Neither allowed group is in this signed-in session. There is no default role or additional AppProject grant to supply Application visibility. This explains the empty list despite the user's Kubernetes administrative access. The display nameadmin in an SSO session does not establish the built-in local Argo administrator's permissions.

The c5-admin/writer/reader/denied accounts belong to the Registry integration realm; using them is not the missing step for this OpenShift SSO login. No Registry role or Keycloak client change is needed to explain the symptom.

## Next change, if requested

Correct the operator-managed ArgoCD.spec.rbac configuration with an explicitly selected OpenShift group-to-Argo-role mapping (or a verified SSO subject mapping). A dedicated group can grant only the intended Application read or administrative scope. Retain the empty default role so this need not grant every authenticated user access. Adding the owner to the Kubernetes system:cluster-admins group is unnecessary to solve an Argo-only visibility issue, because Kubernetes privileges are already directly granted.

No proposed change is applied or granted by this diagnosis. This task does not create a group, change RBAC, sync an Application, run a policy test, start a workload or alter any of the four client Jobs. External notifications remain unchanged/disabled. The browser was left on User Info for inspection; no cookies, tokens or passwords were read or saved by the assistant.

## Scope and source

Two GET-only discovery attempts are retained: the first stopped at a404for an incorrectly assumed instance-prefixed RBAC ConfigMap name; the second used actual argocd-rbac-cm/argocd-cm and completed. Total26API GET requests, no resource writes. User-assisted browser SSO/navigation provided the visible session claims, without a synthetic authentication or data test. Four Jobs were freshly suspended/active0. Shared workspace docs/reviews/argocd-visibility-2026-11-29/ contains sanitized JSON receipts that bind instance/configuration/identity/Application observations; no full credential/config Secret was read.

[Argo CD RBAC documentation](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/) describes default policies and SSO role/claim mapping. It is a current upstream model reference; the actual deployed CR/ConfigMap, server image andv3.5.6+c2b1e30 UI are the installation-specific evidence. No policy was executed in a test harness. This is a current read-only diagnosis, not a new deployment or security qualification campaign.
