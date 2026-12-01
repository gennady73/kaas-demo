rows=[]
for suffix in ['a','b']:
 a=get('application','openshift-gitops','kaas-sbx-tenants-'+suffix);u=get('kafkauser','kaas-kafka','kaas-sbx-'+suffix+'-consumer')
 ready=(a['status'].get('operationState',{}).get('phase')=='Succeeded'and a['status'].get('sync',{}).get('status')=='Synced'and a['status']['sync'].get('revision')==PUB and a['status'].get('health',{}).get('status')=='Healthy'and u['spec']['quotas']['consumerByteRate']==262144 and u['status'].get('observedGeneration')==u['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in u['status']['conditions']))
 rows.append({'tenant':suffix,'ready':ready,'application':{'metadata':meta(a),'spec':a['spec'],'sync':a['status'].get('sync'),'health':a['status'].get('health'),'operationState':a['status'].get('operationState')},'consumer':{'metadata':meta(u),'spec':u['spec'],'status':u['status']}})
 if suffix=='a':A_QUOTA_READY=ready
 if suffix=='b':B_QUOTA_READY=ready
save('quota-reconciliation-current',rows);print('QUOTA_READY',[(r['tenant'],r['ready'])for r in rows],flush=True)
