rows=[]
for suffix in ['a','b']:
 a=get('application','openshift-gitops','kaas-sbx-tenants-'+suffix);s=a.get('status',{});rows.append({'tenant':suffix,'metadata':meta(a),'target_revision':a['spec']['source']['targetRevision'],'automatic_sync_enabled':bool(a['spec'].get('syncPolicy',{}).get('automated')),'sync':s.get('sync'),'health':s.get('health'),'resources':s.get('resources',[]),'conditions':s.get('conditions',[]),'operation_phase':s.get('operationState',{}).get('phase')})
save('quota-Argo-comparison',rows);print('QUOTA_COMPARISON',[{'tenant':r['tenant'],'sync':r['sync'],'out_of_sync':[(x['kind'],x['name'])for x in r['resources']if x.get('status')!='Synced']}for r in rows],flush=True)
