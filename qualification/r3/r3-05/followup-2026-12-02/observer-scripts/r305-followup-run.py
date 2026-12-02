assert jobs()==json.loads((E/'four-Jobs-before.json').read_text())
assert all(j.get('status',{}).get('active',0)==0 for j in get('jobs','kaas-demo')['items'])
docs=list(yaml.safe_load_all((E/'prepared.disabled.yaml').read_text()));cm,arm,job=docs;runtime=json.loads(cm['data']['runtime.json']);plan=json.loads(cm['data']['plan.json']);assert plan['maximum_seconds']==300 and plan['planned_maximum_original_bytes']==3993000 and plan['maximum_original_bytes']==4000000
for name in [cm['metadata']['name'],arm['metadata']['name']]:assert not oc(['get','configmap',name,'-n','kaas-demo','--ignore-not-found','-o','name']).stdout.strip()
assert not oc(['get','job',job['metadata']['name'],'-n','kaas-demo','--ignore-not-found','-o','name']).stdout.strip()
for n,h in json.loads(cm['data']['sources.json'])['files'].items():assert hashlib.sha256(cm['data'][n].encode()).hexdigest()==h
assert hashlib.sha256(cm['data']['plan.json'].encode()).hexdigest()==runtime['plan_sha256']
assert all(c['ready']for p in get('pods','kaas-demo')['items'] if p['metadata'].get('labels',{}).get('kaas.example.com/r2-component')=='evidence' for c in p['status']['containerStatuses'])
runtime.update(execution_authorized=True,deployment_authorized=True,authority_reference='Owner authorization: one bounded R3-05 quota/fairness follow-up 2026-12-02; no deletion/notifications; original Jobs held',job_start_unix_ms=int(time.time()*1000));cm['data']['runtime.json']=json.dumps(runtime,indent=2)+'\n';arm['data']['enabled']='true';job['spec']['suspend']=False
raw=yaml.safe_dump_all([cm,arm,job],sort_keys=False).encode();(E/'runtime.json').write_text(cm['data']['runtime.json']);(E/'executed-bounded-job.yaml').write_bytes(raw)
p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=20s','create','-f','-','-o','name'],input=raw,env=ENV,capture_output=True,pass_fds=(fd,),timeout=30);save('bounded-run-create',{'exit_code':p.returncode,'stdout':p.stdout.decode(),'stderr':p.stderr.decode()[:500]});assert p.returncode==0
R305_JOB=job['metadata']['name'];actual=get('configmap','kaas-demo',cm['metadata']['name']);assert actual['data']==cm['data'];save('installed-source-receipt',{'metadata':meta(actual),'data_sha256':{n:hashlib.sha256(v.encode()).hexdigest()for n,v in actual['data'].items()},'exact_runtime_match':True});print('ONE_BOUNDED_RUN_STARTED',R305_JOB,runtime['job_start_unix_ms'],flush=True)
