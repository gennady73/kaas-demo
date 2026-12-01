E=G/'qualification/r3/r3-04/bounded-run-2026-12-01'
assert jobs()==json.loads((O/'four-Jobs-before.json').read_text())
for j in get('jobs','kaas-demo')['items']:
 assert j.get('status',{}).get('active',0)==0 and(j['spec'].get('suspend')is True or any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[]))),'OTHER_CLIENT_JOB_ACTIVE'
k=get('kafka','kaas-kafka','kaas-dev');assert any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions'])
for kind in ['kafkatopics','kafkausers']:
 data=get(kind,'kaas-kafka');rows=[d for d in data['items']if d['metadata']['name'].startswith(('kaas-sbx-a-','kaas-sbx-b-'))];assert len(rows)==4
 assert all(any(c['type']=='Ready'and c['status']=='True'for c in d['status']['conditions'])for d in rows)
 (E/(kind+'-before.json')).write_text(json.dumps([{'metadata':meta(d),'spec':d['spec'],'status':d['status']}for d in rows],indent=2)+'\n')
raw=(E/'metadata-before.yaml').read_bytes();buildcmd(['create','--dry-run=server','-f','-','-o','name'],raw);created=buildcmd(['create','-f','-','-o','name'],raw);(E/'metadata-before-created.json').write_text(json.dumps({'objects':created.decode().splitlines(),'scope':'metadata-only; no topic data'},indent=2)+'\n')
print('METADATA_BEFORE_SUBMITTED',flush=True)
