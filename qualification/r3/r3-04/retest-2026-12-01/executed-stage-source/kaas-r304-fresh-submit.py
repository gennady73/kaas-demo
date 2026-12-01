# Old record reconciliation must close before admitting fresh originals.
assert json.loads((G/'qualification/r3/r3-04/drain-2026-12-01/original-message-reconciliation.json').read_text())['status']=='ORIGINAL_EIGHT_EVENTUALLY_RECONCILED'
assert jobs()==json.loads((O/'four-Jobs-before.json').read_text())
for suffix in ['a','b']:
 u=get('kafkauser','kaas-kafka','kaas-sbx-'+suffix+'-consumer');assert u['spec']['quotas']['consumerByteRate']==262144 and u['status']['observedGeneration']==u['metadata']['generation']
F=G/'qualification/r3/r3-04/retest-2026-12-01';runtime=json.loads((F/'planned-runtime.not-armed.json').read_text());assert runtime['profile']['run_id']=='r3-payload-20261201-1928'
job=list(yaml.safe_load_all((G/'packaging/r3-payload-runtime/client.disabled.yaml').read_text()))[2];job['metadata']['name']='kaas-r304-payload-20261201-1928'
for v in job['spec']['template']['spec']['volumes']:
 if v['name']=='arming':v['configMap']['name']='kaas-r304-arm-20261201-1928'
 if v['name']=='execution':v['configMap']['name']='kaas-r304-runtime-20261201-1928'
for j in get('jobs','kaas-demo')['items']:
 assert j.get('status',{}).get('active',0)==0 and(j['spec'].get('suspend')is True or any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[])))
assert not oc(['get','job',job['metadata']['name'],'-n','kaas-demo','--ignore-not-found','-o','name']).stdout.strip()
runtime.update(mode='ONE_BOUNDED_PAYLOAD_RUN',execution_authorized=True,deployment_authorized=True,authority_reference='C0 owner2026-12-01 bounded R3-04 retests with approved quota correction',job_start_unix_ms=int(time.time()*1000));job['spec']['suspend']=False
cm={'apiVersion':'v1','kind':'ConfigMap','metadata':{'name':'kaas-r304-runtime-20261201-1928','namespace':'kaas-demo'},'immutable':True,'data':{'runtime.json':json.dumps(runtime,indent=2)+'\n'}};arm={'apiVersion':'v1','kind':'ConfigMap','metadata':{'name':'kaas-r304-arm-20261201-1928','namespace':'kaas-demo'},'immutable':True,'data':{'enabled':'true'}}
raw=yaml.safe_dump_all([cm,arm,job],sort_keys=False).encode();(F/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n');(F/'executed-single-retest.yaml').write_bytes(raw);create_objects(raw,'fresh-payload-create');FRESH_JOB=job['metadata']['name'];print('FRESH_EIGHT_RECORD_RETEST_SUBMITTED',FRESH_JOB,flush=True)
