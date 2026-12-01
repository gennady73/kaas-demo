assert json.loads((O/'metrics-readiness.json').read_text())['status']=='RAW_QUERY_INPUTS_HEALTHY_AND_COLLISION_FREE'
nodes=get('nodes')['items'];save('Nodes-readiness',[{'metadata':meta(n),'conditions':n['status'].get('conditions',[])}for n in nodes]);assert all(any(c['type']=='Ready'and c['status']=='True'for c in n['status'].get('conditions',[]))for n in nodes),'Node_notReady'
for ns in ['kafka-operator','openshift-gitops']:
 pods=get('pods',ns)['items'];save('operator-Pod-readiness-'+ns,[{'metadata':meta(p),'phase':p['status'].get('phase'),'Ready':any(c['type']=='Ready'and c['status']=='True'for c in p['status'].get('conditions',[]))}for p in pods]);assert all(any(c['type']=='Ready'and c['status']=='True'for c in p['status'].get('conditions',[]))for p in pods if p['status'].get('phase')not in ['Succeeded','Failed'])
B=G/'gitops/registration-candidates/dashboard-recordings';MON=G/'packaging/r3-maintenance-offline/monitoring';PIN='8dffad4b5271c31e25f09d9ceac0dd034452947a'
boot=list(yaml.safe_load_all((B/'controller-rbac.yaml').read_text()))+[yaml.safe_load((B/'project.yaml').read_text())]
application=yaml.safe_load((B/'application.yaml.template').read_text().replace('${ACTIVATION_COMMIT}',PIN));rendered=list(yaml.safe_load(Path('/tmp/kaas-dashboard-rendered-20261201.yaml').read_text()))if False else list(yaml.safe_load_all(Path('/tmp/kaas-dashboard-rendered-20261201.yaml').read_text()))
assert len(rendered)==2 and sum(len(g['rules'])for d in rendered for g in d['spec']['groups'])==9
for filename,obj in zip(['broker.yaml.disabled','evidence-platform.yaml.disabled'],sorted(rendered,key=lambda d:d['metadata']['name'])):
 # Sorted names broker before evidence; exact semantic equality proves no new expression/label.
 assert obj==yaml.safe_load((MON/filename).read_text())
for obj in boot+[application]+rendered:
 kind=obj['kind'];name=obj['metadata']['name'];ns=obj['metadata']['namespace']
 resource={'AppProject':'appprojects.argoproj.io','Application':'applications.argoproj.io','Role':'roles','RoleBinding':'rolebindings','PrometheusRule':'prometheusrules.monitoring.coreos.com'}[kind]
 assert get(resource,ns,name,optional=True)is None,'new_resource_name_collision_'+name
 # Server dry-run only; admission may evaluate but no object is persisted.
 args=['create','--dry-run=server','-f','-','-o','json']
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','--cache-dir=/tmp/kaas-dashboard-oc-cache']+args,input=json.dumps(obj).encode(),env=ENV,capture_output=True,pass_fds=(fd,),timeout=25)
 operations.append({'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'action':'SERVER_DRY_RUN_CREATE_ONLY','kind':kind,'namespace':ns,'name':name,'exit_code':p.returncode});save('operations',operations)
 assert p.returncode==0,'server_dryrun_failed_'+kind+'_'+name
 response=json.loads(p.stdout);save('dryrun-'+kind+'-'+ns+'-'+name,{'metadata':meta(response),'kind':response['kind'],'admitted':True,'persisted':False})
assert jobs()==json.loads((O/'client-Jobs-before.json').read_text()),'client_Job_drift'
save('readiness-gate',{'status':'PASS_FOR_NINE_RECORDING_RULES_ONLY','observed_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'existing10Applications_manual_SyncedHealthy':True,'Nodes_and_relevant_operators_Ready':True,'Kafka_tenants_Pods_PVC_Ready':True,'current_three_broker_targets_and_five_gauge_families_healthy':True,'core_evidence_series_available_for_own_kaas_demo_namespace':True,'evaluation_plane':'ExistingUWMThanosRuler,no leaf-prometheus label;live namespace/rule selectors match. OpenShift4.21 own-project/core metric query support documented;post-sync values must prove actual evaluation. No new platform rule.','source_rules_original_commit':PIN,'original_nine_expressions_and_metadata_unchanged':True,'new_objects_server_dryruns_passed':8,'narrow_namespace_create_and_named_update_patch_grant_required':True,'delete_grant':False,'rule_alert_entries':0,'receiver_route_mutations':0,'new_Pods_PVCs':0,'four_client_Jobs_unchanged_suspended':True,'live_tests_Kafka_data':0,'persistent_cluster_writes_so_far':0})
print('Readiness gatepassed;8objectserver dryrunsvalid,9exactrecordings;nodes/operatorsReady,fourJobsunchanged;no persistentwrites yet.',flush=True)
