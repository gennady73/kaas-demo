# SECRET boundary: existing contract and remaining choice

**Offline reconciliation, not a new access grant or a security PASS.** Reuses the accepted owner-only contract in `qualification/r3/r3-01/README.md`, its mount reconciliation, and the scoped service-account decisions published at98fa182. No Secret read, token issuance, tenant creation or workload is executed by this document.

The current boundary has three different actors:

1. Tenant Kafka clients authenticate as their own SCRAM principals and use literal own-topic/group ACLs. These service actors are external to the Kafka service boundary even when running inside OpenShift. A SCRAM credential is not a Kubernetes API credential.
2. The R2 harness is a trusted operator-owned test workload that deliberately mounts all four tenant credentials. It cannot be used to claim hostile tenant Secret isolation.
3. Platform operators/controllers have separately authorized control-plane capabilities. ArgoCD AppProjects and broker ACLs do not remove their Kubernetes rights.

## Proposed minimal sandbox disposition

Retain the already accepted owner-only, trusted-workload sandbox contract. Advertise the scoped Kafka ACL/authentication results; explicitly exclude arbitrary tenant-created Pods, tenant Kubernetes accounts, malicious shared-namespace administrators and admission-bypass resistance. This adds no resources and does not pretend the absence of a service-account token is an RBAC denial. It is a proposed qualification-claim disposition, **not cancellation of the original broader tenant-isolation requirement**.

Under this choice, the full hostile-Kubernetes-tenant SECRET claim would be marked NOT_CLAIMED for a limited sandbox release, not PASS. The existing ten-denial/three-control access review remains applicable only to its actual tokenless probe SA. C0 has not silently changed the remaining-nine count or accepted this proposal for the user.

If hostile tenant workload isolation is desired now, select the actual tenant namespace/service-account and allowed workload/mount/admission contract. Namespace-separated credentials and workload authority need their own design; a new role name or dummy SA alone does not prove the real tenant boundary. That selection is the sole unresolved threat-model decision, not a reason to repeat R2 or the completed AUTH/KCA/KHOST tests.

## Concrete review inputs when that claim is selected

For the selected actual subject, collect effective decisions for get/list/watch Secrets; create/patch/update Pods and workload controllers; exec/attach/log access to credential holders; service-account token issuance; role/binding creation, bind/escalate and impersonation; applicable SCC/admission capabilities. Review provider namespace kaas-kafka and test/provider-client namespace kaas-demo only where relevant, rather than assuming namespace placement implies separation. Inventory actual role/binding and admission paths, who may set trusted network labels, and who may mount each tenant credential. Use a scoped allowed nonsecret positive control such as `/version`; no positive Secret-content read is necessary.

Use metadata-only authorization reviews and sanitized capability inventories first. A simulated deny is not enforcement against an actual stolen credential or a privileged admission path. Do not create a hostile workload, issue a token, copy credentials, change labels/policies or read Secret values to fill this proposal. Any unexpected protected capability or missing control stops claim closure.
