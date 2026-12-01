# Sandbox Registry UI and Keycloak login

**Current evidence overlay, December 1:** use the [launch handoff](sandbox-launch-handoff-2026-12-01.md) for current URLs/health and the Keycloak bootstrap status exception. The later [Registry role/schema acceptance](registry-role-schema-validation-2026-11-30.md) and [no-role/deletion follow-up](registry-denied-delete-followup-2026-11-30.md) supersede older “login only/unqualified permissions” wording for their exact accepted scopes. No login, role or schema test was repeated by this update. Credential commands below are owner guidance, not commands executed here; no passwords or tokens are included.

Updated29November2026. These instructions describe the deployed sandbox. Passwords remain in namespace-local Kubernetes Secrets; this guide contains references and retrieval commands only.

## Prerequisite: authenticate oc

Use an account permitted to read the named Secrets on this sandbox:

```text
https://api.ocp.rddgh.sandbox3088.opentlc.com:6443
```

Confirm your current server before retrieving credentials:

```bash
oc whoami --show-server
```

Run the following credential commands in your own terminal. Their output is sensitive; keep it out of Git, chat, screenshots and shared logs. No Secret or application changes are needed to log in.

## Registry UI

Open [Red Hat build of Apicurio Registry](https://kaas-c5-registry-ui.apps.ocp.rddgh.sandbox3088.opentlc.com). Select **Log in** if prompted. The login uses Keycloak realm **kaas-c5-poc**.

| Username | Configured Registry role | Password key in keycloak/kaas-c5-realm-bootstrap |
| --- | --- | --- |
| c5-admin | sr-admin: Registry administrator | c5-admin-password |
| c5-writer | sr-developer: developer | c5-writer-password |
| c5-reader | sr-readonly: read-only | c5-reader-password |
| c5-denied | No Registry role; login identity only | c5-denied-password |

Retrieve the password for c5-admin:

```bash
oc -n keycloak get secret kaas-c5-realm-bootstrap \
  -o jsonpath='{.data.c5-admin-password}' | base64 --decode
```

For another listed account, replace c5-admin-password with that account's key from the table. The command may print without a trailing newline. Sign out or use a separate browser session to select another account; an existing SSO session may sign you in automatically.

A successful login establishes authentication for the observed session. The configured roles describe intended permissions; permission enforcement has not been qualified by the reported logins. In particular, c5-denied is a valid identity without a Registry role. The publisher service-account client is not a human browser-login account.

The owner reports that Registry logins passed for all users and their current views are empty. The supplied screenshot specifically shows c5-reader with0groups,0artifacts,0versions and no recent artifacts. No schema/artifact was created during the first healthy deployment. Record the current empty view as an observation; it does not prove write permissions, isolation or global data inventory.

Registry API base URL, for reference only: https://kaas-c5-registry-api.apps.ocp.rddgh.sandbox3088.opentlc.com. No API/schema or Kafka test is required by this login guide.

## Keycloak administration

Open the [Red Hat build of Keycloak Admin Console](https://sso.apps.ocp.rddgh.sandbox3088.opentlc.com/admin/master/console/).

Retrieve the stored bootstrap administrator username and password from the existing dedicated Secret:

```bash
oc -n keycloak get secret keycloak-initial-admin \
  -o go-template='{{range $key,$value := .data}}{{$key}}: {{$value | base64decode}}{{"\n"}}{{end}}'
```

Use the username and password returned by this command. The guide does not assume a literal administrator username. Registry accounts have Registry roles; administration of Keycloak realms uses the Keycloak administrator.

After signing in:

1. Open the realm selector and choose **kaas-c5-poc**.
2. Open **Clients**. The imported application clients are **c5-registry-api**, **c5-registry-ui** and **c5-registry-publisher**, alongside that realm's defaults.
3. Open **Users** for the human accounts from the table, and **Realm roles** for sr-admin, sr-developer and sr-readonly. Viewing configuration needs no credential or policy change.

The supplied Keycloak screenshot is the **master** realm view: its account URLs contain /realms/master/. It shows kaas-c5-poc-realm and sso-realm entries. Select kaas-c5-poc to inspect the Registry application clients; the master-realm kaas-c5-poc-realm entry is a different client identifier from c5-registry-api/ui/publisher. Preserve the existing master and sso realm configuration used by the sandbox.

The configured issuer is https://sso.apps.ocp.rddgh.sandbox3088.opentlc.com/realms/kaas-c5-poc. Initial RealmImport/bootstrap Secrets are not a password-rotation reconciler; after an explicitly authorized manual credential change, use the current managed credential rather than assuming the original bootstrap value was rotated automatically.

## Argo CD reference and the supplied empty view

**Access restored:** the [applied owner-group mapping](argocd-owner-access-result-2026-11-29.md) now permits OpenShiftadmin through kaas-sandbox-argocd-admins →role:admin. Sign out/back in through OpenShift to refresh an older session. All9Applications were visibly Healthy/Synced after this refresh; no tests ran.

**Historical diagnosis before the mapping fix, November 29:** the [diagnosis](argocd-visibility-diagnosis-2026-11-29.md) confirmed all9Applications exist/Healthy/Synced. The signed-in OpenShiftadmin lacks the two groups mapped by Argo RBAC, with no default role. No permission change was made. The screenshot-only observations below retain their original scope.

The deployed GitOps instance is [openshift-gitops](https://openshift-gitops-server-openshift-gitops.apps.ocp.rddgh.sandbox3088.opentlc.com).

The screenshot shows ArgoCDv3.5.6+c2b1e30 with no applications visible. Its address and effective account permissions are not visible, so the image alone cannot establish which instance was opened, whether RBAC filters the view or whether Applications were removed. The earlier29November deployment API snapshot observed six selected Applications Synced/Healthy in openshift-gitops; it is retained as dated evidence, not a fresh query for this documentation task.

For a read-only comparison, a permitted operator can confirm the instance hostname and Application inventory:

```bash
oc -n openshift-gitops get argocd openshift-gitops \
  -o jsonpath='{.status.host}'
oc -n openshift-gitops get applications.argoproj.io \
  -o custom-columns='NAME:.metadata.name,SYNC:.status.sync.status,HEALTH:.status.health.status'
```

Confirm the URL and visible account before changing Applications. These commands are documentation only; the assistant did not execute them or investigate the live empty view in this task.

## Evidence and execution boundary

[User report and supplied screenshots](evidence/login-observations-2026-11-29/README.md) distinguish manual observations from configured roles and earlier automated deployment-readiness evidence. [First healthy deployment](first-healthy-deployment-2026-11-29.md) records installed versions/source pins and startup fixes.

All four client Jobs must remain suspended. No test, producer/consumer, schema write, sync, deployment, credential rotation or external notification follows from this guide. This documentation update made no cluster calls and retrieved no credential values.
