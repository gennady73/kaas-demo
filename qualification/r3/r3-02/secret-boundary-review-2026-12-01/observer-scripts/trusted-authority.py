# Trusted controller rights are recorded as trust-boundary facts, not tenant denies.
assert json.loads((O/'permission-conclusion.json').read_text())['all_expected_decisions']is True
trusted=[]
def trust_review(role,ns,name,verb,resource,targetns,expected):
 principal='system:serviceaccount:'+ns+':'+name;imp=['--as='+principal,'--as-group=system:serviceaccounts','--as-group=system:serviceaccounts:'+ns,'--as-group=system:authenticated']
 p=oc(['auth','can-i',verb,resource,'-n',targetns]+imp,check=False);answer=p.stdout.decode().strip();assert p.returncode in [0,1]and answer in ['yes','no']
 trusted.append({'role':role,'subject':principal,'verb':verb,'resource':resource,'namespace':targetns,'allowed':answer=='yes','expected_from_installed_RBAC':expected,'match':(answer=='yes')is expected});save('trusted-controlplane-decisions',trusted)
 assert trusted[-1]['match'],'trusted_controlplane_RBAC_discrepancy'
for ns in ['kaas-demo','kaas-kafka']:
 for verb in ['get','list','watch']:trust_review('existing_Argo_controller_TCB','openshift-gitops','openshift-gitops-argocd-application-controller',verb,'secrets',ns,True)
for verb in ['get','list','watch']:trust_review('existing_User_Operator_TCB','kaas-kafka','kaas-dev-entity-operator',verb,'secrets','kaas-kafka',True)
trust_review('existing_broker_named_TLS_credential','kaas-kafka','kaas-dev-kafka','get','secrets/kaas-dev-dual-role-0','kaas-kafka',True)
trust_review('existing_broker_cannot_read_tenant_credential_via_API','kaas-kafka','kaas-dev-kafka','get','secrets/kaas-sbx-a-producer','kaas-kafka',False)
save('trusted-authority-conclusion',{'status':'EXISTING_TRUSTED_CONTROLPLANE_CAPABILITIES_CONFIRMED','decisions':len(trusted),'all_match_installed_role_binding_inventory':True,'Argo_wildcard_cluster_read_includes_Secrets':True,'UserOperator_Secret_management_TCB':True,'broker_named_TLS_get_does_not_imply_tenant_password_get':True,'Secret_API_reads':0,'RBAC_changes':0,'least_privilege_controller_claim':False,'tenant_controller_isolation_claim':False})
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
print('Trusted controlplane scope confirmed by11policyreviews; broad Argo/Operator access retained/documented, no Secret reads or grants',flush=True)
