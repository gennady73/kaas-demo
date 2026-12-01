# Final GET-only preservation;no synthetic client/fault/notification probes.
RULES_EXPECTED={('kaas-kafka','kaas-dashboard-broker'):'broker.yaml.disabled',('kaas-demo','kaas-dashboard-evidence-platform'):'evidence-platform.yaml.disabled'}
actual=[]
for (ns,name),filename in RULES_EXPECTED.items():
 d=get('prometheusrules.monitoring.coreos.com',ns,name);source=yaml.safe_load((G/'packaging/r3-maintenance-offline/monitoring'/filename).read_text());assert d['spec']==source['spec'],'rule_spec_drift'
 assert all('record'in r and 'alert'not in r for g in d['spec']['groups']for r in g['rules'])
 actual.append({'metadata':meta(d),'spec':d['spec'],'tracking_annotation':d['metadata'].get('annotations',{}).get('argocd.argoproj.io/tracking-id'),'status':d.get('status')})
save('PrometheusRules-final',actual)
for ns in ['kaas-kafka','kaas-demo']:
 d=get('prometheusrules.monitoring.coreos.com',ns);assert {r['metadata']['name']for r in d['items']}=={name for n,name in RULES_EXPECTED if n==ns}
 assert all('alert'not in r for obj in d['items']for g in obj['spec']['groups']for r in g['rules'])
 configs=get('alertmanagerconfigs.monitoring.coreos.com',ns);assert configs==observed['alertmanagerconfigs.monitoring.coreos.com-'+ns],'notification_route_drift'
 save('notification-route-preservation-'+ns,{'AlertmanagerConfigs':len(configs['items']),'unchanged_empty':True,'KaaS_alert_rules':0,'receivers_created':0,'external_notifications_sent_by_this_change':0})
final_jobs=jobs();assert final_jobs==json.loads((O/'client-Jobs-before.json').read_text());save('client-Jobs-after',final_jobs)
k=get('kafka','kaas-kafka','kaas-dev');assert k['spec']==observed['Kafka']['spec']and k['metadata']['generation']==observed['Kafka']['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions']);save('Kafka-final',{'metadata':meta(k),'status':k['status'],'spec_unchanged':True})
# Nonterminal Kafka and test namespace workload identities/start/restarts unchanged.
workloads=[]
for ns in ['kaas-kafka','kaas-demo']:
 before=json.loads((O/('baseline-Pods-'+ns+'.json')).read_text());after=get('pods',ns)['items'];bmap={x['metadata']['uid']:x for x in before};amap={p['metadata']['uid']:p for p in after};assert bmap.keys()==amap.keys(),'Pod_identity_set_changed_'+ns
 for uid,b in bmap.items():
  p=amap[uid];assert p['status'].get('startTime')==b['startTime']and {c['name']:c.get('restartCount')for c in p['status'].get('containerStatuses',[])}==b['restarts'],'Pod_restart_or_start_change'
  if p['status'].get('phase')not in ['Succeeded','Failed']:assert any(c['type']=='Ready'and c['status']=='True'for c in p['status'].get('conditions',[]))
 workloads.append({'namespace':ns,'same_Pod_UID_start_restart_counts':True,'Pods':len(after)})
save('workload-preservation',workloads)
# Do not infer a monitoring rollout from normal rule/config reloads: verify CR specs stable.
for key,kind,ns,name in [('UWM-Prometheus','prometheuses.monitoring.coreos.com','openshift-user-workload-monitoring','user-workload'),('UWM-Ruler','thanosrulers.monitoring.coreos.com','openshift-user-workload-monitoring','user-workload'),('Platform-Prometheus','prometheuses.monitoring.coreos.com','openshift-monitoring','k8s')]:
 d=get(kind,ns,name);assert d['spec']==observed[key]['spec']and d.get('status',{}).get('availableReplicas',0)>=1;save('final-'+key,{'metadata':meta(d),'spec_unchanged':True,'status':d.get('status')})
apps_after=[a for a in get('applications.argoproj.io','openshift-gitops')['items']if a['metadata']['name'].startswith('kaas-')];old_apps={a['metadata']['name']:a for a in apps};new_apps={a['metadata']['name']:a for a in apps_after};assert set(new_apps)==set(old_apps)|{'kaas-dashboard-recordings'}
for name,a in new_apps.items():
 assert not a['spec'].get('syncPolicy',{}).get('automated')and not a.get('operation')and a['status']['sync']['status']=='Synced'and a['status']['health']['status']=='Healthy'
 if name in old_apps:assert a['spec']==old_apps[name]['spec'],'existing_Application_spec_changed'
save('Applications-final',[{'metadata':meta(a),'spec':a['spec'],'sync':a['status'].get('sync'),'health':a['status'].get('health')}for a in apps_after])
# Source must match both original8dffad4and wrappercommit;load tests remain disabled.
for filename in ['payload.disabled.json','quota.disabled.json','recovery.disabled.json','continuity-selection.disabled.json']:
 d=json.loads((G/'packaging/r3-maintenance-offline'/filename).read_text());assert all(d[k]is False for k in ['execution_enabled','deployment_enabled','workloads_enabled'])
result={'status':'DASHBOARD_ONLY_RECORDINGS_ACTIVE_AND_VERIFIED','observed_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'original_rules_commit':'8dffad4b5271c31e25f09d9ceac0dd034452947a','activation_wrapper_commit':ACTIVATION,'Application':'openshift-gitops/kaas-dashboard-recordings','manual_sync_count':1,'source_rule_files_unchanged':True,'PrometheusRules':2,'recording_expressions':9,'actual_recorded_values_and_freshness_verified':True,'rule_health_API_verified':(O/'rule-evaluation-health.json').exists(),'KaaS_Applications_SyncedHealthy_manual':len(apps_after),'existing10Application_specs_unchanged':True,'automatic_sync':False,'prune':False,'force':False,'retry_limit':0,'delete_permissions_granted':False,'KaaS_alert_entries_or_routes_created':0,'external_notifications_sent':0,'Kafka_spec_generation_unchanged_Ready':True,'Kafka_demo_Pod_UID_start_restart_counts_unchanged':True,'four_client_Jobs_UID_RV_unchanged_suspended_active0':True,'load_workload_selection_flags':False,'new_Pods_or_PVCs':0,'no_broker_rollout':True,'monitoring_CR_specs_unchanged_Ready':True,'live_tests':0,'producer_consumer_or_Kafka_topic_data':0,'explicit_deletes':0,'full_production_or_recovery_capacity_qualification':False}
save('result',result);print('Finalpreservationpassed:11manualAppsSyncedHealthy,exact9recordings,nobrokerrollout,existingPods/Jobsunchanged,notifications/deletion/dataoff.',flush=True)
