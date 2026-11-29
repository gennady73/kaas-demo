# Sandbox owner access to the managed Argo CD instance

Applied29November2026 under the user's explicit request to map OpenShiftadmin into Argo CD and verify Application visibility.

- OpenShift Group: **kaas-sandbox-argocd-admins**, sole member **admin**.
- Managed resource: **openshift-gitops/openshift-gitops**, kind ArgoCD.
- Added policy: `g, kaas-sandbox-argocd-admins, role:admin`.
- Existing system:cluster-admins/cluster-admins mappings retained; defaultPolicy remains empty and scopes remains [groups].

This grants the named sandbox owner Argo CD administrator access, matching the instance's existing administrator-role policy. It does not grant the authenticated-user population access, change Kubernetes cluster-role bindings or add Registry c5-* identities. Group membership is a separate OpenShift configuration from the Keycloak Registry realm.

[openshift-group.json](openshift-group.json) and [argocd-rbac-desired.json](argocd-rbac-desired.json) record the intended group and partial ArgoCD configuration. These are configuration records, outside active Kustomize/GitOps roots; no new Application or automatic sync was introduced. The live change used a resource-version/UID/old-RBAC-guarded JSON patch against the ArgoCD CR. The operator reconciled argocd-rbac-cm; the generated ConfigMap was not edited directly.

After the group change, sign out of Argo CD and select **Log in via OpenShift** to refresh SSO claims. Existing sessions may retain older claims. This refresh was completed here using the existing OpenShift SSO session, without password/token/cookie inspection. The rendered Applications page then showed **9Synced /9Healthy**, all9names visible; no sync/refresh-all/deploy/data-test button was used. A screenshot attempt failed in the browser backend; the visible DOM observation is recorded, and no screenshot artifact is claimed.

The four client Jobs were checked before and after the configuration update: suspended/active0, unchanged resource versions. No test suite, AUTH/data probe, producer/consumer, Kafka configuration change, notification or Application sync ran. This is access configuration plus requested UI verification, not a new qualification campaign.

[Result](../../../docs/argocd-owner-access-result-2026-11-29.md). [Portable verification receipts](evidence/) include before/after managed/generated RBAC, group membership, unchanged Job snapshots and the visible Application counts. Parent workspace docs/reviews/argocd-owner-access-2026-11-29/ retains original execution provenance.

Rollback, only if explicitly requested: remove this single group-to-role line from the managed ArgoCD CR and, after checking any later use, remove the owner membership/group. Retain existing mappings/default/scopes. Refresh the SSO session after any membership change; do not restore the entire earlier CR or alter Applications/Jobs. No rollback was performed.
