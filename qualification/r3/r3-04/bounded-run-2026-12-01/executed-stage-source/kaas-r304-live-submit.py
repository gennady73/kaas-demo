assert (E/'initial-offsets.json').exists(),'INITIAL_OBSERVER_REQUIRED'
assert jobs()==json.loads((O/'four-Jobs-before.json').read_text())
# Metadata observer must have terminated successfully; no concurrent client.
assert get('job','kaas-demo','kaas-r304-offset-before-20261201')['status'].get('succeeded')==1
runtime=json.loads((E/'planned-runtime.not-armed.json').read_text());assert runtime['profile']['run_id']=='r3-payload-20261201-1646';assert runtime['image_reference']==json.loads((O/'verified-image.json').read_text())['image']
job=list(yaml.safe_load_all((G/'packaging/r3-payload-runtime/client.disabled.yaml').read_text()))[2];job['metadata']['name']='kaas-r304-payload-20261201-1646';job['spec']['suspend']=False
for v in job['spec']['template']['spec']['volumes']:
 if v['name']=='arming':v['configMap']['name']='kaas-r304-arming-20261201-1646'
 if v['name']=='execution':v['configMap']['name']='kaas-r304-runtime-20261201-1646'
# No duplicate submission or automatic rerun.
assert not oc(['get','job',job['metadata']['name'],'-n','kaas-demo','--ignore-not-found','-o','name']).stdout.strip()
# Anchor immediately before the bounded API submission; includes startup/scheduling.
runtime.update({'mode':'ONE_BOUNDED_PAYLOAD_RUN','execution_authorized':True,'deployment_authorized':True,'authority_reference':'C0 owner 2026-12-01 explicit single R3-04 run','job_start_unix_ms':int(time.time()*1000)})
cm={'apiVersion':'v1','kind':'ConfigMap','metadata':{'name':'kaas-r304-runtime-20261201-1646','namespace':'kaas-demo'},'immutable':True,'data':{'runtime.json':json.dumps(runtime,indent=2)+'\n'}}
arm={'apiVersion':'v1','kind':'ConfigMap','metadata':{'name':'kaas-r304-arming-20261201-1646','namespace':'kaas-demo'},'immutable':True,'data':{'enabled':'true'}}
raw=yaml.safe_dump_all([cm,arm,job],sort_keys=False).encode();(E/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n');(E/'single-run-executed.yaml').write_bytes(raw)
created=buildcmd(['create','-f','-','-o','name'],raw);(E/'single-run-created.json').write_text(json.dumps({'objects':created.decode().splitlines(),'attempt':1,'automatic_retry':False,'anchor_unix_ms':runtime['job_start_unix_ms']},indent=2)+'\n');print('SINGLE_PAYLOAD_ATTEMPT_SUBMITTED',runtime['job_start_unix_ms'],flush=True)
