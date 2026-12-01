assert json.loads((O/'readiness.json').read_text())['status']=='PASS_READ_ONLY_HTTP_PREREQUISITES'
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
latest,sl=capture_binding();identity=['address','namespace','pod_name','pod_uid','service_name','service_uid'];assert all(latest[k]==binding[k]for k in identity);binding=latest;save('backend-at-registration',binding)
assert get('configmap','kaas-demo','kaas-r2-sink-trust')['data']['service-ca.crt']==ca
armed=json.loads((P/'disabled/profile-hhost.disabled.json').read_text());now=int(time.time())
armed.update(status='AUTHORIZED_ONE_BOUNDED_HHOST_ATTEMPT',run_id='r3-hhost-v1-r1',execution_enabled=True,deployment_enabled=True,source_resource_commit=RUNTIME,authorization_reference='user-2026-12-01-one-HTTP-hostname-mismatch-from-d7ba0cb',window_start_epoch=now-2,window_end_epoch=now+598,backend_pin=binding,service_ca_sha256=hashlib.sha256(ca.encode()).hexdigest())
CMNAME=NAME+'-armed-20261201';assert get('configmap','kaas-demo',CMNAME,optional=True)is None
raw=json.dumps(armed,indent=2)+'\n';approval=hashlib.sha256(raw.encode()).hexdigest();save('authorized-profile',armed)
save('execution-stop-record',{'status':'AUTHORIZED_ONE_HHOST_ATTEMPT','case':'R3-02-HHOST','package_commit':PIN,'runtime_source_commit':RUNTIME,'authority':armed['authorization_reference'],'profile_sha256':approval,'window_start_epoch':armed['window_start_epoch'],'window_end_epoch':armed['window_end_epoch'],'Job':NAME,'new_Job_suspended_initially':True,'phase_seconds':20,'client_seconds':90,'Job_seconds':120,'outer_observer_seconds':150,'HTTP_GET_invocations_max':3,'negative_invocations_max':1,'automatic_retries':0,'Kafka_requests':0,'topic_value_bytes':0,'credential_headers':0,'Secret_mounts':0,'deletion_enabled':False,'external_notifications_enabled':False,'protected_Jobs':'All eleven prior names UID/RV and suspendtrue/active0 unchanged','stop':'On failure, inconclusive, excess Pod/output/deadline/drift, suspend only new Job by UID; do not retry or start another case. API loss relies on outer120sJob/90sprocess caps then report unknown until refreshed.','custody':'At least7days in sandbox plus byte-identical shared workspace export'})
resources=list(yaml.safe_load_all((P/'disabled/resources-hhost.yaml.disabled').read_text()))
for d in resources:
 d['metadata']['annotations']={'kaas.example.com/activation':'authorized-one-bounded-HHOST-from-d7ba0cb','kaas.example.com/package-commit':PIN,'kaas.example.com/runtime-source-commit':RUNTIME}
 if d['kind']=='ConfigMap':d['metadata']['name']=CMNAME;d['data']['profile.json']=raw
 if d['kind']=='Job':
  for v in d['spec']['template']['spec']['volumes']:
   if v['name']=='source':v['configMap']['name']=CMNAME
  for e in d['spec']['template']['spec']['containers'][0]['env']:
   if e['name']=='R3_HTTP_APPROVED_PROFILE_SHA256':e['value']=approval
(O/'registered-resources.yaml').write_text(yaml.safe_dump_all(resources,sort_keys=False))
for d in resources:
 actual=json.loads(oc(['create','-f','-','-o','json'],json.dumps(d).encode()).stdout);save('registered-'+d['kind'].lower(),{'kind':d['kind'],'metadata':{k:actual['metadata'].get(k)for k in ['name','namespace','uid','resourceVersion']},'suspend':actual.get('spec',{}).get('suspend'),'immutable':actual.get('immutable')})
j=get('job','kaas-demo',NAME);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
print('HHOST resources created; new Job suspended; no HTTP probe started',flush=True)
