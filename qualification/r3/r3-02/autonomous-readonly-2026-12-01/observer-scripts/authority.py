# New actual source principal; no existing successful SA case repeated and no token issued.
NEGNS='kaas-r3-negative-peer';SA='kaas-r3-net-k-negative-v1'
principal='system:serviceaccount:'+NEGNS+':'+SA
sa=get('serviceaccount',NEGNS,SA);assert sa['automountServiceAccountToken']is False
save('authority-subject',{'username':principal,'namespace':NEGNS,'SA_UID':sa['metadata']['uid'],'canonical_groups':['system:serviceaccounts','system:serviceaccounts:'+NEGNS,'system:authenticated'],'mounted_API_token':False,'purpose':'Actual newly created NET-K probe SA; not an invented tenant principal'})
imp=['--as='+principal,'--as-group=system:serviceaccounts','--as-group=system:serviceaccounts:'+NEGNS,'--as-group=system:authenticated']
# Previously measured exact-image allow and get-Secret denies are inherited from NET-K receipt,
# not repeated merely to populate this review.
checks=[('list','secrets','kaas-demo',None),('watch','secrets','kaas-demo',None),('list','secrets','kaas-kafka',None),('watch','secrets','kaas-kafka',None),('create','pods',NEGNS,None),('patch','pods',NEGNS,None),('update','deployments.apps',NEGNS,None),('create','pods','kaas-demo','exec'),('create','pods','kaas-demo','attach'),('get','pods','kaas-demo','log'),('create','serviceaccounts','kaas-demo','token'),('create','serviceaccounts',NEGNS,'token'),('create','roles.rbac.authorization.k8s.io',NEGNS,None),('create','rolebindings.rbac.authorization.k8s.io',NEGNS,None),('bind','roles.rbac.authorization.k8s.io',NEGNS,None),('escalate','roles.rbac.authorization.k8s.io',NEGNS,None),('impersonate','serviceaccounts','kaas-demo',None)]
results=[]
for verb,resource,namespace,subresource in checks:
 p=oc(['auth','can-i',verb,resource,'-n',namespace]+(['--subresource='+subresource]if subresource else[])+imp,check=False)
 value=p.stdout.decode().strip();results.append({'verb':verb,'resource':resource,'subresource':subresource,'namespace':namespace,'allowed':value=='yes','raw_decision':value,'command_exit':p.returncode});save('new-source-authority-decisions',results)
 assert value=='no'
# Metadata-only exact binding inventory; do not inspect Secret contents or manufacture a tenant identity.
role=get('role','kaas-demo','kaas-r3-negative-peer-image-pull');binding=get('rolebinding','kaas-demo','kaas-r3-negative-peer-image-pull');save('new-source-image-Role',role);save('new-source-image-RoleBinding',binding)
assert role['rules']==[{'apiGroups':['image.openshift.io'],'resources':['imagestreams/layers'],'resourceNames':['kaas-r2-runner-05a3f2d'],'verbs':['get']}]
assert binding['subjects']==[{'kind':'ServiceAccount','name':SA,'namespace':NEGNS}]
save('authority-conclusion',{'status':'SCOPED_NEW_NETWORK_SOURCE_AUTHORITY_REVIEW_PASS_FULL_SECRET_OPEN','negative_new_decisions':len(results),'all_denied':True,'positive_control_reused':'qualification/r3/r3-02/net-k-run-2026-12-01/negative-source-authorization.json exactrunner layers yes, otherimage and getSecrets no','Secret_operations':0,'tokens_minted':0,'workloads_created':0,'grants_changed':0,'hostile_tenant_Kubernetes_isolation':'NOT_QUALIFIED_NO_ACTUAL_TENANT_PRINCIPAL_ADMISSION_MODEL_SELECTED','accepted_owner_run_scope':'Existing trusted operator harness remains; cannot claim that harness isolates mutually hostile Kubernetes tenants','full_SECRET_case_closed':False,'required_future_input':'Only if selecting broader hostile-tenant claim: real tenant Kubernetes subject/namespace/workload-admission contract; no new preference needed merely to preserve accepted owner-only sandbox.'})
print('Read-only authority review:17new source decisions denied, inherited image positive retained; fullSECRET not overclaimed',flush=True)
