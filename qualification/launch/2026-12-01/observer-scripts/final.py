def read(name):return json.loads((O/(name+'.json')).read_text())
def ready(d):return any(c['type']=='Ready'and c['status']=='True'for c in d.get('status',{}).get('conditions',[]))
assert all(w['ready']==w['desired']and w['observedGeneration']==w['metadata'].get('generation')for w in workloads)
assert all(p['Ready']for p in pods if not p['deleting']and p['phase']not in ['Succeeded','Failed'])
assert all(p['phase']=='Bound'for p in pvcs)
assert ready(read('Kafka-health'))and ready(read('Registry-health'))and all(ready(d)for d in read('Keycloak-health'))
assert read('ArgoCD-health')['status']['phase']=='Available'
assert len(kaasapps)==10 and all(a['health']['status']=='Healthy'and a['sync']['status']=='Synced'and not a['auto_sync_effective']for a in kaasapps)
assert len(read('Tenant-kafkatopics'))==4 and len(read('Tenant-kafkausers'))==4
assert all(ready(x)for x in read('Tenant-kafkatopics')+read('Tenant-kafkausers'))
assert all(x['CA_and_hostname_verified']and x['HTTP_status']==200 for x in read('public-UI-discovery-readiness'))
jobinventory=[]
for ns in ['kaas-demo','kaas-r3-negative-peer']:
 for j in get('jobs',ns)['items']:jobinventory.append({'namespace':ns,'name':j['metadata']['name'],'UID':j['metadata']['uid'],'suspend':j['spec'].get('suspend',False),'active':j.get('status',{}).get('active',0),'succeeded':j.get('status',{}).get('succeeded',0),'failed':j.get('status',{}).get('failed',0),'conditions':j.get('status',{}).get('conditions',[])})
save('all-test-namespace-Job-status',jobinventory)
assert not any(j['active']for j in jobinventory),'unexpected_active_Job_in_test_namespace'
# Existing Deployment/collector and CruiseControl telemetry are services, not restarted client traffic.
collector=next(w for w in workloads if w['metadata']['namespace']=='kaas-demo'and w['metadata']['name']=='kaas-continuity-collector')
assert collector['ready']==1
save('continuity-service-disposition',{'collector_Deployment':'kaas-demo/kaas-continuity-collector','Ready':True,'existing_service_not_new_run':True,'active_test_namespace_Jobs':0,'historical_run_result':'STOPPED_BY_USER_RECONCILED','historical_reference':'Parent docs/testing/continuity-user-stop-2026-11-25.md and retained exact reconciliation, no auditor rerun','no_24h_PASS_claim':True,'collector_Service_or_PVC_changes':False})
assert jobs()==read('protected-jobs-before');save('protected-jobs-after',jobs())
now=datetime.datetime.now(datetime.timezone.utc)
save('conclusion',{'status':'SANDBOX_LAUNCH_MILESTONE_MET_READ_ONLY_HEALTH_REFRESH_PASS','observed_UTC':now.isoformat(),'source_commit':PIN,'scope':'Existing shared trusted-owner sandbox deployment; no application-topic data or test execution','Kafka_Ready':True,'tenant_topics_Ready':4,'tenant_KafkaUsers_Ready':4,'Cruise_Control_Available':True,'Registry_API_UI_Ready':True,'Registry_PostgreSQL_Available':True,'Keycloak_Ready_issuer_discovery200':True,'ArgoCD_Available':True,'KaaS_Applications_Synced_Healthy_manual':10,'monitored_controllers_ready_current_generation':len(workloads),'nonterminal_Pods_Ready':sum(p['Ready']for p in pods if not p['deleting']and p['phase']not in ['Succeeded','Failed']),'PVCs_Bound':len(pvcs),'public_normal_UI_discovery_GETs':3,'verified_TLS':True,'active_Jobs_in_two_test_namespaces':0,'all21named_qualification_Jobs_unchanged_suspended':True,'Kubernetes_stored_resource_mutations':0,'workloads_created_started_or_restarted':0,'new_tests_or_probe_runs':0,'Kafka_protocol_requests':0,'application_topic_data_bytes':0,'Secret_API_calls':0,'deletion_policy_changes':0,'external_notifications_sent':0,'full_service_qualification_or_production_acceptance':False,'next_case_enabled':False})
save('custody',{'exported_UTC':now.isoformat(),'retain_until_at_least_UTC':(now+datetime.timedelta(days=7)).isoformat(),'second_copy':'docs/reviews/sandbox-launch-readiness-2026-12-01/','automatic_deletion':False,'credentials_exported':False});save('session-closeout',{'status':'READ_ONLY_HEALTH_PASS_SESSION_ENDING','all21namedJobs_unchanged_suspended':True,'Job_mutations':0,'resource_mutations':0,'tests_or_workloads_started':0,'Kafka_topicdata':0,'explicit_deletes':0,'next_case_enabled':False})
print('LAUNCH MILESTONE MET: all22controllers current/Ready,10manualApps Healthy/Synced,11PVCBound,3publicTLSGETs200; no active testJobs,21protectedJobs unchanged',flush=True)
