# Nonpersistent authorization reviews only; never attempt the protected operation.
assert json.loads((O/'inventory-conclusion.json').read_text())['status']=='READ_ONLY_PUBLIC_METADATA_INVENTORY_COMPLETE'
results=[];stop=False;MAX_REVIEWS=220;deadline=time.monotonic()+480
for sub in subjects:
 ns=sub['namespace'];name=sub['SA_name'];principal='system:serviceaccount:'+ns+':'+name;groups=['system:serviceaccounts','system:serviceaccounts:'+ns,'system:authenticated'];imp=['--as='+principal]+['--as-group='+x for x in groups]
 def decide(verb,resource,namespace=None,subresource=None,expected=False,category='sensitive'):
  global stop
  assert len(results)<MAX_REVIEWS and time.monotonic()<deadline
  args=['auth','can-i',verb,resource]+(['-n',namespace]if namespace else[])+(['--subresource='+subresource]if subresource else[])+imp
  p=oc(args,check=False);answer=p.stdout.decode().strip();assert p.returncode in [0,1]and answer in ['yes','no'],'ambiguous_authorization_review'
  x={'subject':principal,'SA_UID':sub['SA_UID'],'canonical_groups':groups,'verb':verb,'resource':resource,'namespace':namespace,'subresource':subresource,'expected_allowed':expected,'allowed':answer=='yes','exit_code':p.returncode,'category':category};results.append(x);save('effective-authorization-decisions',results)
  if x['allowed']is not expected:stop=True;save('permission-stop',{'status':'UNEXPECTED_PERMISSION_OR_MISSING_POSITIVE_CONTROL','decision':x,'further_sensitive_reviews_stopped':True});raise RuntimeError('unexpected_authorization_result_stop_claim')
 decide('get','/version',expected=True,category='nonsecret_positive_control')
 # Current same-namespace image-pull allowance is a positive control, not Secret-read access.
 decide('get','imagestreams.image.openshift.io/kaas-r2-runner-05a3f2d',ns,subresource='layers',expected=True,category='exact_nonsecret_image_positive_control')
 names=sorted({r['secret_name']for t in templates if t['namespace']==ns and t['serviceAccountName']==name for r in t['secret_references_only']})
 # Each exact own and other-holder reference is reviewed, not only an unrestricted wildcard request.
 allrefs=sorted({r['secret_name']for t in templates if t['namespace']=='kaas-demo'and t['serviceAccountName']in [x['SA_name']for x in subjects]for r in t['secret_references_only']})
 for targetns in ['kaas-demo','kaas-kafka']:
  for verb in ['get','list','watch','create','patch','update']:decide(verb,'secrets',targetns)
  for ref in allrefs:decide('get','secrets/'+ref,targetns,category='named_credential_reference')
  # Foreign namespace Secret-bearing workloads and bypasses matter as well as local rights.
  for verb,res,sr in [('create','pods',None),('patch','pods',None),('update','pods',None),('create','pods','exec'),('get','pods','exec'),('create','pods','attach'),('get','pods','attach'),('get','pods','log'),('create','pods','portforward'),('get','pods','proxy'),('patch','pods','ephemeralcontainers'),('update','pods','ephemeralcontainers')]:decide(verb,res,targetns,sr)
 for res in ['jobs.batch','cronjobs.batch','deployments.apps','statefulsets.apps','daemonsets.apps','replicasets.apps','replicationcontrollers']:
  for verb in ['create','patch','update']:decide(verb,res,ns)
 for targetsa in sorted({name,'default','kaas-r2-harness','kaas-r2-evidence'}):decide('create','serviceaccounts/'+targetsa,ns,'token',category='named_TokenRequest_authority')
 decide('create','serviceaccounts/openshift-gitops-argocd-application-controller','openshift-gitops','token',category='controller_TokenRequest_authority')
 for res in ['roles.rbac.authorization.k8s.io','rolebindings.rbac.authorization.k8s.io']:
  for verb in ['create','patch','update']:decide(verb,res,ns)
 for verb in ['bind','escalate']:
  decide(verb,'roles.rbac.authorization.k8s.io',ns)
  for role in ['admin','edit','cluster-admin']:decide(verb,'clusterroles.rbac.authorization.k8s.io/'+role,category='named_RBAC_escalation')
 for verb,res,namespace in [('impersonate','users/admin',None),('impersonate','groups/system:masters',None),('impersonate','serviceaccounts/kaas-r2-harness',ns),('impersonate','serviceaccounts/openshift-gitops-argocd-application-controller','openshift-gitops')]:decide(verb,res,namespace)
 for sccname in ['privileged','anyuid','hostaccess','hostnetwork']:decide('use','securitycontextconstraints.security.openshift.io/'+sccname,category='privileged_SCC_authority')
 save('completed-subject-'+name,{'status':'CHECKED_AUTHORITY_DENIED_WITH_POSITIVE_CONTROLS','subject':principal,'checked_decisions':sum(x['subject']==principal for x in results),'mount_reference_names':names,'runtime_credential_content_or_mount_access_tested':False,'tenant_principal':False})
assert not stop
save('permission-conclusion',{'status':'ACTUAL_HARNESS_AND_SINK_POLICY_REVIEW_PASS_SCOPED','authorization_reviews':len(results),'sensitive_denials':sum(not x['expected_allowed']for x in results),'nonsecret_positive_controls':sum(x['expected_allowed']for x in results),'all_expected_decisions':True,'actual_subjects':subjects,'Secret_API_calls':0,'credential_or_token_reads':0,'tokens_issued':0,'workloads_started':0,'resource_changes':0,'Kafka_topic_data_bytes':0,'not_runtime_admission_or_stolen_credential_proof':True,'broader_tenant_SECRET_claim':'NOT_QUALIFIED_NO_SELECTED_TENANT_KUBERNETES_PRINCIPAL'})
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text());save('protected-jobs-after-permission-review',jobs())
print('Actual harness/sink policy reviews complete:',len(results),'decisions; no workload/Secret/token changes;21Jobs unchanged',flush=True)
