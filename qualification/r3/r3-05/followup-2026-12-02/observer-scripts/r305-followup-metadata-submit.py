# One metadata-only Job; reads existing topology/offset observer ConfigMaps.
for file in ['qualification/r3/r3-05/readiness-2026-12-01/topology-before.yaml','qualification/r3/r3-04/bounded-run-2026-12-01/metadata-before.yaml']:
 desired=next(yaml.safe_load_all((G/file).read_text()));actual=get('configmap','kaas-demo',desired['metadata']['name']);assert actual['data']==desired['data'],'metadata source drift'
metadata_job=yaml.safe_load((G/'qualification/r3/r3-05/run-2026-12-01/metadata-after.yaml').read_text());metadata_job['metadata']['name']='kaas-r305-meta-before-20261202q1';raw=yaml.safe_dump(metadata_job,sort_keys=False).encode();(E/'metadata-before.yaml').write_bytes(raw)
assert not oc(['get','job',metadata_job['metadata']['name'],'-n','kaas-demo','--ignore-not-found','-o','name']).stdout.strip()
p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=20s','create','-f','-','-o','name'],input=raw,env=ENV,capture_output=True,pass_fds=(fd,),timeout=30);assert p.returncode==0,p.stderr.decode()[:200];save('metadata-before-create',{'objects':p.stdout.decode().splitlines(),'kafka_data_bytes':0});print('METADATA_ONLY_JOB_SUBMITTED',flush=True)
