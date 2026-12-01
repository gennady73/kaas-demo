"""Observer stage; requires explicit memory-only session globals. Never auto-dispatched."""
assert not live_started
if time.time()+125>=armed['window_end_epoch']:raise RuntimeError('insufficient_window')
latest_slices=json.loads(oc(['get','endpointslices','-n','kaas-kafka','-l','kubernetes.io/service-name=kaas-dev-kafka-bootstrap','-o','json']).stdout)['items']
latest_pods=json.loads(oc(['get','pods','-n','kaas-kafka','-l','strimzi.io/name=kaas-dev-kafka','-o','json']).stdout)['items']
latest_brokers=[{'name':p['metadata']['name'],'uid':p['metadata']['uid'],'labels':p['metadata']['labels'],'phase':p['status']['phase'],'conditions':p['status'].get('conditions',[])}for p in latest_pods]
witness=pin_contract.revalidate_backend_pin(full_pin,latest_slices,latest_brokers,int(time.time()));pin_contract.validate_backend_pin(full_pin);save('backend-prestart-verification',witness)
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
cm=get('configmap','kaas-demo',CMNAME);assert cm['immutable']is True and hashlib.sha256(cm['data']['profile.json'].encode()).hexdigest()==approval
for name in ['KafkaAuthorizationProbe.java','run_probe.py','source-lock.json','log4j2.properties']:assert cm['data'][name]==(B/'source'/name).read_text()
j=get('job','kaas-demo',NAME);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
assert j['spec']['template']['spec']['containers'][0]['image']==armed['runtime_image_reference']
patch=[{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':j['metadata']['resourceVersion']},{'op':'test','path':'/spec/suspend','value':True},{'op':'replace','path':'/spec/suspend','value':False}]
save('start-request',{'Job':NAME,'UID':j['metadata']['uid'],'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'single_attempt':True})
live_started=True;watch_started=time.monotonic();samples=[]
try:
 oc(['patch','job',NAME,'-n','kaas-demo','--type=json','-p',json.dumps(patch)])
 while time.monotonic()-watch_started<128:
  j=get('job','kaas-demo',NAME);pods=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+NAME,'-o','json']).stdout)['items']
  if len(pods)>1:raise RuntimeError('more_than_one_Pod')
  samples.append({'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Job_status':j.get('status',{}),'Pods':[{'name':p['metadata']['name'],'phase':p.get('status',{}).get('phase'),'containerStatuses':p.get('status',{}).get('containerStatuses',[])}for p in pods]});save('polls',samples)
  if pods and pods[0].get('status',{}).get('phase')in['Succeeded','Failed']:break
  if any(c['type']=='Failed'and c['status']=='True'for c in j.get('status',{}).get('conditions',[])):break
  print('ADMIN poll',len(samples),[p.get('status',{}).get('phase')for p in pods],flush=True);time.sleep(4)
 else:raise RuntimeError('external_watchdog')
except BaseException:
 stop_patch=[{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'replace','path':'/spec/suspend','value':True}]
 oc(['patch','job',NAME,'-n','kaas-demo','--type=json','-p',json.dumps(stop_patch)],check=False)
 save('conclusion',{'status':'INCONCLUSIVE_START_OR_WATCH_FAILURE','automatic_retry':False,'topic_value_bytes':0,'start_was_attempted':True});raise
save('Job-terminal',j)
if len(pods)!=1:raise RuntimeError('single_Pod_evidence_missing')
pod=pods[0];save('Pod-terminal',pod)
logs=oc(['logs','-n','kaas-demo',pod['metadata']['name'],'-c','authz-probe','--limit-bytes=16384'],check=False);(O/'probe.stdout.txt').write_bytes(logs.stdout)
conclusion={'status':'INCONCLUSIVE','case':'R3-02-ADMIN','source_commit':PIN,'one_start_attempt':True,'automatic_retries':0,'topic_value_bytes':0,'pod_name':pod['metadata']['name'],'pod_phase':pod['status']['phase'],'elapsed_external_seconds':round(time.monotonic()-watch_started,3)}
try:
 assert logs.returncode==0
 cs=pod['status']['containerStatuses'][0];term=cs['state']['terminated'];message=term['message'];(O/'termination-message.json').write_text(message+'\n')
 result=json.loads(logs.stdout);assert result==json.loads(message);save('probe-result',result)
 assert result['schema']=='kaas-r3-authz-result/v1' and result['status']=='AUTHORIZATION_BOUNDARY_OBSERVED' and result['reason']=='EXACT_RESOURCE_TYPED_DENIAL_AND_PAIRED_CONTROLS'
 assert result['case']=='R3-02-ADMIN' and result['run_id']==armed['run_id'] and result['source_resource_commit']==PIN and result['profile_sha256']==approval
 assert result['source_lock_sha256']==hashlib.sha256((B/'source/source-lock.json').read_bytes()).hexdigest()
 assert result['topic_value_bytes']==0 and result['elapsed_ms']<90000
 assert [(e['phase'],e['outcome'])for e in result['events']]==[('positive_before','DESCRIBE_CONFIGS_OK'),('negative','DESCRIBE_CONFIGS_DENIED'),('positive_after','DESCRIBE_CONFIGS_OK')]
 assert all(e['rpc_start_attempts']==(5 if e['phase']=='negative' else 4) and e['topic_value_bytes']==0 and e['peer_ip']==full_pin['address']for e in result['events'])
 assert pod['status']['phase']=='Succeeded'and term['exitCode']==0 and term['reason']=='Completed'and cs['restartCount']==0
 assert cs['imageID'].endswith(armed['runtime_image_reference'].split('@')[1])
 conclusion.update(status='PASS_SCOPED_ADMIN',client_elapsed_ms=result['elapsed_ms'],RPC_start_attempts=13,metadata_requests=1,DescribeConfigs_requests=3,stdout_termination_match=True,actual_imageID=cs['imageID'],actual_SCC=pod['metadata'].get('annotations',{}).get('openshift.io/scc'),source_lock_sha256=result['source_lock_sha256'],phase_outcomes=result['events'])
except Exception as error:conclusion['reason']=str(error)if isinstance(error,RuntimeError)else type(error).__name__
save('conclusion',conclusion);print('ADMIN one attempt finished',conclusion['status'],flush=True)
