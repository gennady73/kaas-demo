# Argo CD owner access restored —29November2026

**APPLIED AND VERIFIED:** the managed ArgoCD configuration now maps the dedicated OpenShift Group kaas-sandbox-argocd-admins to role:admin. Its only member isadmin. After signing out and back in through OpenShift, the Applications page visibly showed all9Applications,9Synced/9Healthy and0OutOfSync/Degraded/Syncing.

The default role remains empty; both existing administrator-group mappings and the [groups] scope remain unchanged. No Kubernetes cluster-role binding or Registry/Keycloak realm changed. This grants the named sandbox owner Argo CD administrative access; c5-* accounts and the general authenticated-user groups receive no new role.

The live update created the dedicated Group and patched only spec.rbac on openshift-gitops/openshift-gitops, guarded by the current UID/resourceVersion/old value. The operator then reconciled argocd-rbac-cm. Before/after observations confirm the intended policy in both managed CR and generated ConfigMap. The immediate API-token group response still listed only the earlier groups; the new-session outcome was verified through actual visible Application access, without inferring the cache behavior, decoding JWTs or reading cookies. No post-refresh group-claim export is claimed.

Desired resources and local result are in [owner-access configuration](../platform/gitops/owner-access/README.md). [Published verification receipts](../platform/gitops/owner-access/evidence/) include before/after RBAC, Group membership, identical before/after Job resource versions, API mutation receipts and a transcribed visible-DOM observation. The browser's screenshot capture failed; no screenshot artifact or screenshot-based proof is claimed. The browser remains on Applications for user inspection.

All four existing client Jobs stayed suspended/active0. No test suite, permission test harness, AUTH/data probe, producer/consumer, Kafka change, Application sync, notification change or other deployment ran. Normal SSO refresh and requested UI visibility verification were the only browser actions. Credential values were not read or stored; the API bearer was memory-only and cleared on process exit.

To use the change in another existing browser session, sign out of Argo CD and choose Log in via OpenShift again. Keep the Applications themselves unchanged. The owning publication commit versions the desired configuration, verification receipts and this result. Publication does not reapply the mapping or run tests.
