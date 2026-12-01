assert jobs()==json.loads((G/'qualification/r3/r3-04/correction-2026-12-01/original-four-Jobs-final.json').read_text())
k=get('kafka','kaas-kafka','kaas-dev');assert any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions']);save('Kafka-before',{'metadata':meta(k),'spec':k['spec'],'status':k['status']})
users=[u for u in get('kafkausers','kaas-kafka')['items']if u['metadata']['name'].startswith(('kaas-sbx-a-','kaas-sbx-b-'))];assert len(users)==4
for u in users:
 assert u['spec']['quotas']['producerByteRate']==65536 and u['spec']['quotas']['consumerByteRate']==(262144 if u['metadata']['name'].endswith('-consumer') else 65536)and u['spec']['quotas']['requestPercentage']==5
 assert u['status']['observedGeneration']==u['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in u['status']['conditions'])
save('tenant-users-before',[{'metadata':meta(u),'spec':u['spec'],'status':u['status']}for u in users]);save('broker-Pods-before',[{'metadata':meta(p),'node':p['spec']['nodeName']}for p in get('pods','kaas-kafka')['items']if p['metadata']['name'].startswith('kaas-dev-dual-role-')]);print('R305_READINESS_READY',flush=True)
