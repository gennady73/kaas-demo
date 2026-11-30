assert json.loads((O/'readiness-gates.json').read_text())['status']=='PASS_READ_ONLY_PRECONDITIONS'
assert image['image']['metadata']['name']=='sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a'
if jobs()!=json.loads((O/'protected-jobs-before.json').read_text()):raise RuntimeError('protected_jobs_changed_before_registration')
armed=json.loads((B/'disabled/profile-khost.disabled.json').read_text());assert armed['case']=='R3-02-KHOST'
import importlib.util
spec=importlib.util.spec_from_file_location('live_pin_contract',B/'source/run_probe.py');pin_contract=importlib.util.module_from_spec(spec);sys.dont_write_bytecode=True;spec.loader.exec_module(pin_contract)
slices=json.loads((O/'bootstrap-endpoints.json').read_text());brokers=json.loads((O/'broker-readiness.json').read_text());armed['backend_pin']=pin_contract.select_backend(slices,brokers,int(time.time()))
save('selected-backend',armed['backend_pin'])
now=int(time.time());armed.update(status='AUTHORIZED_SINGLE_HOSTNAME_ATTEMPT',execution_enabled=True,deployment_enabled=True,source_resource_commit=PIN,authorization_reference='user-2026-11-30-other-independent-items-KHOST-from-ca940ed',window_start_epoch=now-2,window_end_epoch=now+598)
CMNAME='kaas-r3-khost-v2-r1-armed-20261130'
if get('configmap','kaas-demo',CMNAME,optional=True) is not None:raise RuntimeError('armed_ConfigMap_collision')
raw=(json.dumps(armed,indent=2)+'\n');approval=hashlib.sha256(raw.encode()).hexdigest()
resources=list(yaml.safe_load_all((B/'disabled/resources-khost.yaml.disabled').read_text()))
for d in resources:
 d['metadata']['annotations'].update({'kaas.example.com/activation':'authorized-single-hostname-attempt','kaas.example.com/source-commit':PIN})
 if d['kind']=='ConfigMap':d['metadata']['name']=CMNAME;d['data']['profile.json']=raw
 if d['kind']=='Job':
  for v in d['spec']['template']['spec']['volumes']:
   if v['name']=='source':v['configMap']['name']=CMNAME
  for e in d['spec']['template']['spec']['containers'][0]['env']:
   if e['name']=='R3_TLS_APPROVED_PROFILE_SHA256':e['value']=approval
save('authorized-profile',armed)
save('authorized-run-record',{'case':'R3-02-KHOST','run_id':armed['run_id'],'source_commit':PIN,'authorization_reference':armed['authorization_reference'],'window_start_epoch':armed['window_start_epoch'],'window_end_epoch':armed['window_end_epoch'],'approved_profile_sha256':approval,'maximum_client_seconds':90,'maximum_phase_seconds':20,'Job_seconds':120,'TLS_connections_max':3,'negative_connections_max':1,'Kafka_protocol_requests':0,'application_value_bytes':0,'automatic_retries':0,'KHOST_authorized':True,'deletion_enabled':False,'external_notifications_enabled':False,'custody_days':7,'second_copy':'Shared workspace docs/reviews/r3-kca-v1-r1-2026-11-30/','stop':'Suspend only new KCA Job and verify termination; never retry automatically or relax CA/TLS/verification.'})
(O/'registered-resources.yaml').write_text(yaml.safe_dump_all(resources,sort_keys=False))
for d in resources:
 actual=json.loads(oc(['create','-f','-','-o','json'],json.dumps(d).encode()).stdout)
 save('registered-'+d['kind'].lower(),{'kind':d['kind'],'metadata':{f:actual['metadata'].get(f) for f in ['name','namespace','uid','resourceVersion']},'suspend':actual.get('spec',{}).get('suspend'),'immutable':actual.get('immutable')})
sa=get('serviceaccount','kaas-demo',NAME);save('new-SA',{'name':sa['metadata']['name'],'automountServiceAccountToken':sa.get('automountServiceAccountToken'),'imagePullSecret_names':[x['name'] for x in sa.get('imagePullSecrets',[])]})
j=get('job','kaas-demo',NAME);assert j['spec']['suspend'] is True and j.get('status',{}).get('active',0)==0
print('KHOST resources registered; new Job suspended; no TLS probe started',flush=True)
