jobname=NAME
assert not live_started
# Check the exact immutable selected binding again before any connection.
latest_slices=json.loads(oc(['get','endpointslices','-n','kaas-kafka','-l','kubernetes.io/service-name=kaas-dev-kafka-bootstrap','-o','json']).stdout)['items']
latest_pods=json.loads(oc(['get','pods','-n','kaas-kafka','-l','strimzi.io/name=kaas-dev-kafka','-o','json']).stdout)['items']
latest_brokers=[{'name':p['metadata']['name'],'uid':p['metadata']['uid'],'labels':p['metadata']['labels'],'phase':p['status']['phase'],'conditions':p['status'].get('conditions',[])} for p in latest_pods]
pin_contract.revalidate_backend_pin(armed['backend_pin'],latest_slices,latest_brokers,int(time.time()))
pin_contract.validate_backend_pin(armed['backend_pin'])
save('backend-prestart-verification',{'status':'MATCH','pin':armed['backend_pin'],'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
assert time.time()+125<armed['window_end_epoch']
if jobs()!=json.loads((O/'protected-jobs-before.json').read_text()):raise RuntimeError('protected_jobs_changed_before_run')
j=get('job','kaas-demo',jobname)
assert j['spec']['suspend'] is True and not j.get('status',{}).get('active')
cm=get('configmap','kaas-demo',CMNAME)
assert cm['immutable'] is True
assert hashlib.sha256(cm['data']['profile.json'].encode()).hexdigest()==approval
for filename in ['TlsBoundaryProbe.java','run_probe.py','source-lock.json']:
 assert cm['data'][filename]==(B/'source'/filename).read_text()
assert cm['data']['wrong-ca.crt']==(B/'fixtures/wrong-ca.crt').read_text()
container=j['spec']['template']['spec']['containers'][0]
assert container['image']==armed['runtime_image_reference']
patch=[{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':j['metadata']['resourceVersion']},{'op':'test','path':'/spec/suspend','value':True},{'op':'replace','path':'/spec/suspend','value':False}]
save('start-request',{'job':jobname,'patch':patch,'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'single_attempt':True})
# Mark before sending: an ambiguous patch response must never cause a second start.
live_started=True
oc(['patch','job',jobname,'-n','kaas-demo','--type=json','-p',json.dumps(patch)])
watch_start=time.monotonic();polls=[];terminal=False
try:
 while time.monotonic()-watch_start<128:
  j=get('job','kaas-demo',jobname)
  pods=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+jobname,'-o','json']).stdout)['items']
  if len(pods)>1:raise RuntimeError('more_than_one_probe_pod')
  snap={'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'job_status':j.get('status',{}),'pods':[{'name':p['metadata']['name'],'phase':p.get('status',{}).get('phase'),'containerStatuses':p.get('status',{}).get('containerStatuses',[])} for p in pods]};polls.append(snap);save('polls',polls)
  if len(polls)%3==0:
   if jobs()!=json.loads((O/'protected-jobs-before.json').read_text()):raise RuntimeError('protected_jobs_changed_during_run')
  if pods and pods[0].get('status',{}).get('phase') in ['Succeeded','Failed']:
   terminal=True;break
  if any(c['type']=='Failed' and c['status']=='True' for c in j.get('status',{}).get('conditions',[])):
   terminal=True;break
  print('KHOST poll',len(polls),[p.get('status',{}).get('phase') for p in pods],flush=True)
  time.sleep(4)
 if not terminal:raise RuntimeError('external_watchdog_limit')
except BaseException:
 oc(['patch','job',jobname,'-n','kaas-demo','--type=merge','-p','{"spec":{"suspend":true}}'],check=False)
 raise
save('new-job-terminal',j)
if len(pods)!=1:raise RuntimeError('missing_single_pod_evidence')
pod=pods[0];save('new-pod-terminal',pod)
logs=oc(['logs','-n','kaas-demo',pod['metadata']['name'],'-c','tls-probe','--limit-bytes=16384'],check=False)
(O/'probe.stdout.txt').write_bytes(logs.stdout)
save('probe-log-receipt',{'exit_code':logs.returncode,'stdout_bytes':len(logs.stdout),'stderr_bytes':len(logs.stderr)})
events=oc(['get','events','-n','kaas-demo','--field-selector','involvedObject.name='+pod['metadata']['name'],'-o','json'],check=False)
if events.returncode==0:save('pod-events',json.loads(events.stdout))
# Source suppresses SDK stderr and emits one bounded, nonsecret result object.
conclusion={'status':'INCONCLUSIVE','single_attempt':True,'retry':False,'application_value_bytes':0,'Kafka_protocol_requests':0,'credential_mounts':0,'pod_name':pod['metadata']['name'],'pod_phase':pod.get('status',{}).get('phase'),'actual_SCC':pod['metadata'].get('annotations',{}).get('openshift.io/scc'),'elapsed_external_seconds':round(time.monotonic()-watch_start,3)}
try:
 statuses=pod['status']['containerStatuses'];assert len(statuses)==1
 cs=statuses[0];term=cs['state']['terminated'];message=term.get('message','')
 (O/'termination-message.json').write_text(message+'\n')
 result=json.loads(logs.stdout);termination=json.loads(message)
 save('probe-result',result)
 if result!=termination:raise RuntimeError('stdout_termination_mismatch')
 assert result['schema']=='kaas-r3-tls-result/v1'
 assert result['status']=='TLS_BOUNDARY_OBSERVED' and result['reason']=='PAIRED_CONTROLS_AND_TYPED_BOUNDARY_REJECTION'
 assert [(x['phase'],x['outcome']) for x in result['events']]==[('positive_before','TLS_OK'),('negative','ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN'),('positive_after','TLS_OK')]
 assert term['exitCode']==0 and term['reason']=='Completed' and conclusion['pod_phase']=='Succeeded'
 assert result['elapsed_ms']<90000 and result['profile_sha256']==approval and result['run_id']==armed['run_id']
 assert result['case']=='R3-02-KHOST' and result['source_resource_commit']==PIN
 assert result['kafka_protocol_requests']==0 and result['credential_mounts']==0
 assert [e['chain_accepted'] for e in result['events']]==[True,True,True]
 assert all(e['connections']==1 and e['kafka_protocol_requests']==0 for e in result['events'])
 assert len(set(e['leaf_sha256'] for e in result['events']))==1
 assert all(e['peer_ip']==armed['backend_pin']['address'] for e in result['events'])
 assert result['backend_pin']==armed['backend_pin']
 assert result['source_lock_sha256']==hashlib.sha256((B/'source/source-lock.json').read_bytes()).hexdigest()
 assert result['application_value_bytes']==0
 assert cs['imageID'].endswith(armed['runtime_image_reference'].split('@')[1])
 conclusion.update(status='PASS_SCOPED_KHOST',actual_imageID=cs['imageID'],profile_sha256=approval,source_lock_sha256=result['source_lock_sha256'],phase_outcomes=result['events'],stdout_and_termination_match=True,ephemeral_result_file='Written before stdout by reviewed supervisor; not independently read after container exit',client_elapsed_ms=result['elapsed_ms'])
except Exception as e:
 conclusion['reason']=str(e) if isinstance(e,RuntimeError) else type(e).__name__
save('conclusion',conclusion)
print('ONE_ATTEMPT_FINISHED',conclusion['status'],flush=True)
