# Current saved release/health references only; no sync/rollout/update/test.
import urllib.parse
v=get('clusterversion',name='version');save('release-OpenShift',{'desired':v['status'].get('desired'),'history_head':v['status'].get('history',[None])[0],'conditions':v['status'].get('conditions',[])})
k=get('kafka','kaas-kafka','kaas-dev');save('release-Kafka',k);assert any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions'])and k['status'].get('observedGeneration')==k['metadata']['generation']
for ns in ['kaas-kafka','kaas-demo']:
 claims=get('persistentvolumeclaims',ns)['items'];save('release-PVCs-'+ns,[{'name':c['metadata']['name'],'UID':c['metadata']['uid'],'storage':c.get('status',{}).get('capacity',{}).get('storage'),'phase':c['status']['phase'],'storageClass':c['spec'].get('storageClassName')}for c in claims])
apps=get('applications.argoproj.io','openshift-gitops')['items'];rows=[]
for a in apps:
 if not a['metadata']['name'].startswith('kaas'):continue
 src=a['spec'].get('source',{});url=urllib.parse.urlsplit(src.get('repoURL',''));safeurl=urllib.parse.urlunsplit((url.scheme,url.hostname or'',url.path,'',''))
 rows.append({'name':a['metadata']['name'],'UID':a['metadata']['uid'],'resourceVersion':a['metadata']['resourceVersion'],'source':{'repoURL':safeurl,'path':src.get('path'),'targetRevision':src.get('targetRevision')},'destination':a['spec'].get('destination'),'project':a['spec'].get('project'),'syncPolicy':a['spec'].get('syncPolicy',{}),'status':{'sync':a.get('status',{}).get('sync'),'health':a.get('status',{}).get('health'),'operation_phase':a.get('status',{}).get('operationState',{}).get('phase')},'pending_operation':bool(a.get('operation'))})
save('release-KaaS-Applications',rows)
for ns in ['kafka-operator','openshift-gitops-operator']:
 csv=get('clusterserviceversions.operators.coreos.com',ns)['items'];save('release-operator-CSVs-'+ns,[{'name':x['metadata']['name'],'version':x['spec'].get('version'),'phase':x['status'].get('phase'),'reason':x['status'].get('reason')}for x in csv])
record={'status':'READ_ONLY_CONFIGURATION_SPECIFIC_RELEASE_INVENTORY','observed_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Kafka_Ready':True,'OpenShift_version':v['status'].get('desired',{}).get('version'),'Applications':len(rows),'app_health':[{'name':r['name'],'sync':r['status']['sync'].get('status')if r['status']['sync']else None,'health':r['status']['health'].get('status')if r['status']['health']else None,'auto_sync':bool(r['syncPolicy'].get('automated'))}for r in rows],'manual_syncs_requested':0,'upgrade_approvals':0,'workloads_started':0,'Kafka_data_sent':False,'production_compatibility_or_acceptance':'NOT_INFERRED_FROM_SANDBOX_HEALTH'}
save('release-inventory-conclusion',record);assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
print('Release inventory refreshed: KafkaReady and published App/operator/storage references recorded; no sync/workload changes',flush=True)
