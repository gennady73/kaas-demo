assert A_QUOTA_READY is True and B_QUOTA_READY is True
assert jobs()==json.loads((O/'four-Jobs-before.json').read_text())
for suffix in ['a','b']:
 u=get('kafkauser','kaas-kafka','kaas-sbx-'+suffix+'-consumer');assert u['spec']['quotas']['consumerByteRate']==262144 and u['status']['observedGeneration']==u['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in u['status']['conditions'])
D=G/'qualification/r3/r3-04/drain-2026-12-01';docs=list(yaml.safe_load_all((D/'prepared.disabled.yaml').read_text()));cm,arm,job=docs;config=json.loads(cm['data']['config.json'])
assert config['producing_enabled']is False and config['maximum_records']==4
# Stop before submission if any other currently nonterminal Job can start work.
for j in get('jobs','kaas-demo')['items']:
 assert j.get('status',{}).get('active',0)==0 and(j['spec'].get('suspend')is True or any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[])))
assert not oc(['get','job',job['metadata']['name'],'-n','kaas-demo','--ignore-not-found','-o','name']).stdout.strip()
config.update(execution_authorized=True,deployment_authorized=True,job_start_unix_ms=int(time.time()*1000));cm['data']['config.json']=json.dumps(config,indent=2)+'\n';arm['data']['enabled']='true';job['spec']['suspend']=False
raw=yaml.safe_dump_all([cm,arm,job],sort_keys=False).encode();(D/'config.json').write_text(json.dumps(config,indent=2)+'\n');(D/'executed-single-consume-only.yaml').write_bytes(raw);create_objects(raw,'drain-create');DRAIN_JOB=job['metadata']['name'];print('BOUNDED_CONSUME_ONLY_SUBMITTED',DRAIN_JOB,flush=True)
