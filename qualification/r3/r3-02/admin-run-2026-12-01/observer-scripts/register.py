"""Observer stage; requires explicit memory-only session globals. Never auto-dispatched."""
assert json.loads((O/'readiness.json').read_text())['status']=='PASS_READ_ONLY_PRECONDITIONS'
assert json.loads((O/'observer-provisioning.json').read_text())['observer_provisioned_and_approved'] is True
# Current user window ends16:21:51UTC; reserve5minutes for execution/closeout.
overall_end=int((datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=20)).timestamp())
if time.time()+300>=overall_end:raise RuntimeError('insufficient_authorized_window')
if jobs()!=json.loads((O/'protected-jobs-before.json').read_text()):raise RuntimeError('protected_jobs_changed')
latest_slices=json.loads(oc(['get','endpointslices','-n','kaas-kafka','-l','kubernetes.io/service-name=kaas-dev-kafka-bootstrap','-o','json']).stdout)['items']
latest_pods=json.loads(oc(['get','pods','-n','kaas-kafka','-l','strimzi.io/name=kaas-dev-kafka','-o','json']).stdout)['items']
latest_brokers=[{'name':p['metadata']['name'],'uid':p['metadata']['uid'],'labels':p['metadata']['labels'],'phase':p['status']['phase'],'conditions':p['status'].get('conditions',[])}for p in latest_pods]
full_pin=pin_contract.revalidate_backend_pin(full_pin,latest_slices,latest_brokers,int(time.time()));save('selected-backend-at-registration',full_pin)
armed=json.loads((B/'disabled/profile-admin.disabled.json').read_text());now=int(time.time())
armed.update(observer_provisioned_and_approved=True,status='AUTHORIZED_ONE_FIRST_TIME_ADMIN_ATTEMPT',run_id='r3-admin-v1-r1',execution_enabled=True,deployment_enabled=True,source_resource_commit=PIN,authorization_reference='user-2026-12-01-one-ADMIN-check-prepared-observer-f34b9b5',window_start_epoch=now-2,window_end_epoch=min(now+598,overall_end),backend_pin={key:full_pin[key]for key in ['address','pod_uid','service_uid','observed_epoch']},cluster_ca_sha256=hashlib.sha256(ca['data']['ca.crt'].encode()).hexdigest())
CMNAME='kaas-r3-admin-v1-r1-armed-20261201'
if get('configmap','kaas-demo',CMNAME,optional=True)is not None:raise RuntimeError('armed_CM_collision')
raw=json.dumps(armed,indent=2)+'\n';approval=hashlib.sha256(raw.encode()).hexdigest();save('authorized-profile',armed)
save('execution-stop-record',{'case':'R3-02-ADMIN','source_commit':PIN,'authorization_reference':armed['authorization_reference'],'window_start_epoch':armed['window_start_epoch'],'window_end_epoch':armed['window_end_epoch'],'profile_sha256':approval,'Job':NAME,'client_seconds':90,'Job_seconds':120,'phase_seconds':20,'cold_phase_processes':3,'Kafka_RPC_start_attempts_max':13,'metadata_requests_max':1,'DescribeConfigs_requests_max':3,'topic_value_bytes':0,'application_retries':0,'credential_mounts':'existing tenant A producer plus new scoped read-only observer and public CA','stop':'Only new named Job may be suspended; no automatic retry. Missing/failed control, wrong-layer response, unexpected foreign access, source/peer/evidence drift or deadline is nonpassing.','existing_nine_Jobs':'preserve UID/RV and suspendtrue/active0','deletion_enabled':False,'external_notifications_enabled':False,'custody':'7days in sandbox; exported shared-workspace copy'})
resources=list(yaml.safe_load_all((B/'disabled/resources-admin.yaml.disabled').read_text()))
for d in resources:
 d['metadata']['annotations']={'kaas.example.com/activation':'authorized-one-first-time-admin-attempt','kaas.example.com/source-commit':PIN}
 if d['kind']=='ConfigMap':d['metadata']['name']=CMNAME;d['data']['profile.json']=raw
 if d['kind']=='Job':
  for v in d['spec']['template']['spec']['volumes']:
   if v['name']=='source':v['configMap']['name']=CMNAME
  for e in d['spec']['template']['spec']['containers'][0]['env']:
   if e['name']=='R3_AUTHZ_APPROVED_PROFILE_SHA256':e['value']=approval
(O/'registered-resources.yaml').write_text(yaml.safe_dump_all(resources,sort_keys=False))
for d in resources:
 actual=json.loads(oc(['create','-f','-','-o','json'],json.dumps(d).encode()).stdout)
 save('registered-'+d['kind'].lower(),{'kind':d['kind'],'metadata':{k:actual['metadata'].get(k)for k in ['name','namespace','uid','resourceVersion']},'suspend':actual.get('spec',{}).get('suspend'),'immutable':actual.get('immutable')})
j=get('job','kaas-demo',NAME);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
print('ADMIN resources registered, new Job suspended; no probe started',flush=True)
