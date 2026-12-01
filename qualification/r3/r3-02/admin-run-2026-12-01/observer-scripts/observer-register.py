assert json.loads((O/'observer-prerequisites.json').read_text())['status']=='PASS_EXACT_PINNED_ONE_USER_REVIEW'
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
(O/'observer-registration.yaml').write_bytes(regraw)
for d in registration:
 actual=json.loads(oc(['create','-f','-','-o','json'],json.dumps(d).encode()).stdout);save('observer-registered-'+d['kind'].lower(),actual)
comparison_started=time.monotonic();comparison=[]
while time.monotonic()-comparison_started<150:
 appnow=get('application','openshift-gitops',APP)
 conditions=appnow.get('status',{}).get('conditions',[])
 comparison.append({'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':appnow.get('status',{})});save('observer-comparison-polls',comparison)
 if any(c.get('type')in ['ComparisonError','InvalidSpecError','SyncError'] for c in conditions):raise RuntimeError('observer_comparison_error')
 if appnow.get('status',{}).get('sync',{}).get('revision')==RESOURCE_PIN and appnow['status']['sync'].get('status')=='OutOfSync':break
 time.sleep(4)
else:raise RuntimeError('observer_comparison_timeout_no_sync')
assert appnow['spec']==app['spec'] and not appnow.get('operation') and not appnow.get('status',{}).get('history')
rs=appnow['status'].get('resources',[])
assert len(rs)==1 and rs[0]['kind']=='KafkaUser' and rs[0]['name']==USER and rs[0]['namespace']=='kaas-kafka' and rs[0]['group']=='kafka.strimzi.io'
assert get('kafkauser','kaas-kafka',USER,optional=True)is None
save('observer-pre-sync',appnow)
operation={'initiatedBy':{'username':'admin'},'retry':{'limit':0},'sync':{'revision':RESOURCE_PIN,'prune':False,'syncStrategy':{'apply':{'force':False}},'resources':[{'group':'kafka.strimzi.io','kind':'KafkaUser','name':USER,'namespace':'kaas-kafka'}],'syncOptions':['FailOnSharedResource=true']}}
patch=[{'op':'test','path':'/metadata/uid','value':appnow['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':appnow['metadata']['resourceVersion']},{'op':'add','path':'/operation','value':operation}]
save('observer-sync-request',operation)
oc(['patch','application',APP,'-n','openshift-gitops','--type=json','-p',json.dumps(patch)])
started=time.monotonic();observations=[]
while time.monotonic()-started<180:
 appnow=get('application','openshift-gitops',APP);state=appnow.get('status',{}).get('operationState',{});u=get('kafkauser','kaas-kafka',USER,optional=True)
 observations.append({'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'application_phase':state.get('phase'),'sync':appnow.get('status',{}).get('sync'),'health':appnow.get('status',{}).get('health'),'user_status':u.get('status')if u else None});save('observer-sync-polls',observations)
 if state.get('phase')in ['Failed','Error']:raise RuntimeError('observer_sync_failed')
 if u and state.get('phase')=='Succeeded' and u.get('status',{}).get('observedGeneration')==u['metadata']['generation'] and any(c['type']=='Ready' and c['status']=='True'for c in u.get('status',{}).get('conditions',[])):break
 time.sleep(4)
else:raise RuntimeError('observer_sync_or_ready_timeout')
assert u['spec']==user_expected['spec'] and u['metadata']['labels']['strimzi.io/cluster']=='kaas-dev'
assert appnow['spec']==app['spec'] and appnow['status']['operationState']['syncResult']['revision']==RESOURCE_PIN
save('observer-application-after-sync',appnow);save('observer-user',u)
s=get('secret','kaas-kafka',USER)
assert any(x.get('kind')=='KafkaUser'and x.get('uid')==u['metadata']['uid']for x in s['metadata'].get('ownerReferences',[]))
a=bytearray(base64.b64decode(s['data']['password'],validate=True));assert a and len(a)<=4096 and not any(c in a for c in [0,10,13])
assert get('secret','kaas-demo',USER,optional=True)is None
# Create-only in-memory delivery; stdin and response never enter the operation journal.
delivery={'apiVersion':'v1','kind':'Secret','metadata':{'name':USER,'namespace':'kaas-demo','labels':{'kaas.example.com/purpose':'r3-read-only-admin-control'},'annotations':{'kaas.example.com/source-user-uid':u['metadata']['uid'],'kaas.example.com/source-commit':RESOURCE_PIN}},'type':'Opaque','immutable':True,'data':{'password':s['data']['password']}}
oc(['create','-f','-','-o','name'],json.dumps(delivery).encode(),sensitive=True)
t=get('secret','kaas-demo',USER);b=bytearray(base64.b64decode(t['data']['password'],validate=True));assert hmac.compare_digest(a,b) and t['immutable']is True
save('observer-credential-binding',{'source':{k:s['metadata'].get(k)for k in ['name','namespace','uid','resourceVersion']},'destination':{k:t['metadata'].get(k)for k in ['name','namespace','uid','resourceVersion']},'source_owner_KafkaUser_UID':u['metadata']['uid'],'passwords_match_in_memory':True,'destination_immutable':True,'credential_values_or_hashes_exported':False})
a[:]=b'\0'*len(a);b[:]=b'\0'*len(b);s.clear();t.clear();delivery.clear();del a,b,s,t,delivery
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
save('observer-provisioning',{'status':'PASS_PINNED_MANUAL_GITOPS_OBSERVER_READY_CREDENTIAL_DELIVERED','source_commit':RESOURCE_PIN,'application':APP,'new_KafkaUsers':1,'tenant_ACL_changes':False,'Read_Write_group_cluster_wildcard_grants':False,'automatic_sync':False,'prune':False,'force':False,'secret_delivery':'CREATE_ONLY_MEMORY_STDIN_IMMUTABLE','observer_provisioned_and_approved':True,'probe_starts':0})
print('Observer provisioned by one pinned manual sync; exact read-only ACL Ready; credential delivered without export; no probe started',flush=True)
