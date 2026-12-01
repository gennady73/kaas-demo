# Correct automated-policy interpretation: an empty object enables auto-sync unless enabled:false.
rows=json.loads((O/'release-KaaS-Applications.json').read_text())
for row in rows:
 auto=row['syncPolicy'].get('automated');row['automatic_sync_effectively_enabled']=('automated'in row['syncPolicy']and auto is not None and (not isinstance(auto,dict)or auto.get('enabled')is not False))
assert all(not r['automatic_sync_effectively_enabled']for r in rows);save('release-KaaS-Applications-final',rows)
argocd=get('argocd','openshift-gitops','openshift-gitops');save('release-ArgoCD-public-status',{'name':argocd['metadata']['name'],'namespace':'openshift-gitops','UID':argocd['metadata']['uid'],'resourceVersion':argocd['metadata']['resourceVersion'],'status':argocd.get('status',{}),'RBAC':argocd.get('spec',{}).get('rbac'),'SSO_provider':argocd.get('spec',{}).get('sso',{}).get('provider'),'no_browser_SSO_retest':True})
final=jobs();assert final==json.loads((O/'protected-jobs-before.json').read_text());save('protected-jobs-after',final)
assert not any(x['args'][0]in ['create','patch','apply','delete','replace','exec']for x in operations)
assert not any(x['args'][0]=='get'and x['args'][1]in ['secret','secrets']for x in operations)
save('session-closeout',{'status':'PASS_READ_ONLY_PRESERVATION','all_eighteen_named_Jobs_suspended_active0':True,'all_UID_RV_unchanged':True,'four_R2_client_Job_changes':0,'persistent_resource_changes':0,'new_workloads_or_tests':0,'Kafka_topic_data':False,'Secret_API_reads':0,'tokens_issued':0,'tests_or_emails_sent':False,'additional_authority_decisions':17,'full_SECRET_case':'OPEN_NO_TENANT_PRINCIPAL_SELECTED','monitoring':'Current3targets15gauges/4Bound24GiPVCs24hconfiguration observed; no alert/routing test or deployment','ArgoCD':'10recordedKaaSAppsSyncedHealthyAutoSyncOff','limited_release':'EVIDENCE_JOIN_ONLY_NOT_FULL_SERVICE_SIGNOFF'})
print('Read-only closeout: all18namedJobs unchanged/suspended; no stored-resource mutation or data/test workload',flush=True)
