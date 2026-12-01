assert json.loads((O/'readiness-base.json').read_text())['status'].startswith('PASS_')
assert json.loads((O/'dataplane-readiness.json').read_text())['status']=='READ_ONLY_INSTALLED_OVN_CONFIGURATION_ACCESSIBLE'
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
node=get('node',name=targetnode);assert not node['spec'].get('unschedulable')and any(c['type']=='Ready'and c['status']=='True'for c in node['status']['conditions'])and not any(t.get('effect')in ['NoSchedule','NoExecute']for t in node['spec'].get('taints',[]));save('selected-worker',{'name':targetnode,'UID':node['metadata']['uid'],'allocatable':node['status']['allocatable'],'same_worker_placement':True,'runtime_resources_per_active_Pod':{'requests':{'cpu':'25m','memory':'32Mi'},'limits':{'cpu':'100m','memory':'64Mi'}},'concurrent_test_Pods_max':1})
registrations={};profiles={};approvals={};now=int(time.time());WINDOW_END=now+598
# Keep the completed network observer's ordinary Pod alive8s, inside original15s outer cap,
# to capture its installed logical port/flows. No extra connect or application write.
HOLD_COMMAND='python3 -I /probe/observe.py; rc=$?; sleep 8; exit "$rc"'
for role in ROLES:
 latest,_=capture_binding();assert all(latest[k]==binding[k]for k in identity);binding=latest
 profile=json.loads((B/f'disabled/profile-net-k-{role}.json').read_text());profile.update(status='AUTHORIZED_ONE_NET_K_SEQUENCE',run_id='r3-net-k-v1-r1',execution_enabled=True,deployment_enabled=True,source_resource_commit=PIN,authorization_reference='user-2026-12-01-two-hour-independent-NET-K',window_start_epoch=now-2,window_end_epoch=WINDOW_END,target_pin=binding)
 ds=list(yaml.safe_load_all((B/f'disabled/resources-net-k-{role}.yaml.disabled').read_text()));name=ds[-1]['metadata']['name'];cmname=name+'-armed-20261201';assert get('configmap',ds[-1]['metadata']['namespace'],cmname,optional=True)is None
 source_ns=ds[-1]['metadata']['namespace']
 raw=json.dumps(profile,indent=2)+'\n';approval=hashlib.sha256(raw.encode()).hexdigest();save('authorized-profile-'+role,profile)
 for d in ds:
  d['metadata']['annotations']={'kaas.example.com/activation':'authorized-one-NET-K-sequence','kaas.example.com/source-commit':PIN}
  if d['kind']=='ConfigMap':d['metadata']['name']=cmname;d['data']['profile.json']=raw
  if d['kind']=='Job':
   pod=d['spec']['template']['spec'];pod['nodeSelector']={'kubernetes.io/hostname':targetnode}
   c=pod['containers'][0];c['command']=['timeout','--signal=TERM','--kill-after=2s','15s','sh','-c',HOLD_COMMAND]
   for v in pod['volumes']:
    if v['name']=='source':v['configMap']['name']=cmname
   for e in c['env']:
    if e['name']=='R3_NET_APPROVED_PROFILE_SHA256':e['value']=approval
 (O/('registered-resources-'+role+'.yaml')).write_text(yaml.safe_dump_all(ds,sort_keys=False))
 for d in ds:
  if role=='negative'and d['kind']=='ServiceAccount':
   actual=get('serviceaccount',NEGNS,d['metadata']['name']);assert actual['metadata']['uid']==NEGATIVE_SA_UID and actual['automountServiceAccountToken']is False;continue
  actual=json.loads(oc(['create','-f','-','-o','json'],json.dumps(d).encode()).stdout);save('registered-'+role+'-'+d['kind'].lower(),{'kind':d['kind'],'metadata':{k:actual['metadata'].get(k)for k in ['name','namespace','uid','resourceVersion']},'suspend':actual.get('spec',{}).get('suspend'),'immutable':actual.get('immutable')})
 j=get('job',source_ns,name);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
 registrations[role]={'name':name,'cmname':cmname,'namespace':source_ns};profiles[role]=profile;approvals[role]=approval
save('execution-stop-record',{'case':CASE,'source_commit':PIN,'authority':'user-2026-12-01-two-hour-independent-NET-K','roles':ROLES,'per_role_connect_attempts':1,'total_connect_attempts_max':3,'automatic_retries':0,'per_role_connect_seconds':5,'per_role_observer_seconds':12,'outer_timeout_seconds':15,'Job_seconds':30,'external_role_watch_seconds':45,'overall_sequence_seconds_max':240,'post_observation_Pod_hold_seconds':8,'hold_purpose':'Read-only installed logical-port/flow capture after client exit; within15second outer and30second Job caps, no extra connect','same_worker_as_sink':targetnode,'new_resources':{'ServiceAccount':3,'immutable_ConfigMap':3,'NetworkPolicy':3,'suspended_Job':3},'Kafka_requests':0,'HTTP_requests':0,'application_write_calls':0,'topic_value_bytes':0,'credential_mounts':0,'deletion_enabled':False,'external_notifications_enabled':False,'protected_fifteen_Jobs':'UID/RV unchanged;suspendtrue/active0','stop':'Unexpected negative CONNECTED stops batch; missing/failed allowed control, wrong-layer transport, drift/deadline/evidence is nonpassing. Suspend new named Job only; no retries/cleanup/deletion/other-case follow-on.','security_PASS_requires':'Paired actual permitted TCP controls, negative observation, fresh same destination/source policy and actual installed OVN/OpenFlow corroboration; timeout alone never PASS.','custody':'At least7days in sandbox and byte-identical shared-workspace export'})
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
print('NET-K three phase Jobs created suspended; no connection attempted; source bytes unchanged; original15Jobs preserved',flush=True)
