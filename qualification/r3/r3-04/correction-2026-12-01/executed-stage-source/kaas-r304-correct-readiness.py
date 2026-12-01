assert jobs()==json.loads((G/'qualification/r3/r3-04/bounded-run-2026-12-01/original-four-Jobs-final.json').read_text())
k=get('kafka','kaas-kafka','kaas-dev');assert any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions']);save('Kafka-current',{'metadata':meta(k),'spec':k['spec'],'conditions':k['status']['conditions']})
assert k['spec']['kafka']['version']=='4.2.0'
users=[d for d in get('kafkausers','kaas-kafka')['items']if d['metadata']['name']in ['kaas-sbx-a-consumer','kaas-sbx-b-consumer']];assert len(users)==2
assert all(d['spec']['quotas']['consumerByteRate']==65536 for d in users);save('consumer-users-before',[{'metadata':meta(d),'spec':d['spec'],'status':d['status']}for d in users])
apps=[]
for name in ['kaas-sbx-tenants-a','kaas-sbx-tenants-b']:
 a=get('application','openshift-gitops',name);assert not a['spec'].get('syncPolicy',{}).get('automated');assert not a.get('operation');apps.append({'metadata':meta(a),'spec':a['spec'],'status':a.get('status',{})})
save('tenant-applications-before',apps)
cms=get('configmaps','kaas-kafka')['items'];out=[]
for d in cms:
 for key,value in d.get('data',{}).items():
  if key.endswith(('.config','.properties'))or 'server.config'in key:
   lines=[line for line in value.splitlines()if line.startswith(('quota.window.num=','quota.window.size.seconds='))]
   out.append({'ConfigMap':meta(d),'key':key,'explicit_quota_window_lines':lines})
save('generated-quota-window-overrides',out)
ps=get('pods','kaas-kafka')['items'];brokers=[p for p in ps if p['metadata']['name'].startswith('kaas-dev-dual-role-')];assert len(brokers)==3
save('broker-placement',[{'metadata':meta(p),'node':p['spec']['nodeName'],'imageIDs':[c.get('imageID')for c in p['status'].get('containerStatuses',[])]}for p in brokers]);print('READINESS_READY_NO_EXPLICIT_QUOTA_OVERRIDE',out,flush=True)
