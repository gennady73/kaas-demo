assert not live_started
assert time.time()+150<armed['window_end_epoch']
latest,sl=capture_binding();assert all(latest[k]==binding[k]for k in identity);save('backend-prestart',latest)
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
assert get('configmap','kaas-demo','kaas-r2-sink-trust')['data']['service-ca.crt']==ca
cm=get('configmap','kaas-demo',CMNAME);assert cm['immutable']is True and hashlib.sha256(cm['data']['profile.json'].encode()).hexdigest()==approval
for n in ['http_phase.js','supervise.py','source-lock.json','wrong-ca.crt']:assert cm['data'][n]==(B/'source'/n).read_text()
j=get('job','kaas-demo',NAME);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
assert j['spec']['template']['spec']['containers'][0]['image']==armed['runtime_image_reference']
patch=[{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':j['metadata']['resourceVersion']},{'op':'test','path':'/spec/suspend','value':True},{'op':'replace','path':'/spec/suspend','value':False}]
save('start-request',{'Job':NAME,'UID':j['metadata']['uid'],'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'single_attempt':True})
live_started=True;started=time.monotonic();samples=[]
try:
 oc(['patch','job',NAME,'-n','kaas-demo','--type=json','-p',json.dumps(patch)])
 while time.monotonic()-started<150:
  j=get('job','kaas-demo',NAME);pods=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+NAME,'-o','json']).stdout)['items'];assert len(pods)<=1
  samples.append({'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Job_status':j.get('status',{}),'Pods':[{'name':p['metadata']['name'],'phase':p.get('status',{}).get('phase'),'containerStatuses':p.get('status',{}).get('containerStatuses',[])}for p in pods]});save('polls',samples)
  if pods and pods[0].get('status',{}).get('phase')in ['Succeeded','Failed']:break
  if any(c['type']=='Failed'and c['status']=='True'for c in j.get('status',{}).get('conditions',[])):break
  print('HHOST poll',len(samples),[p.get('status',{}).get('phase')for p in pods],flush=True);time.sleep(3)
 else:raise RuntimeError('EXTERNAL_WATCHDOG')
except BaseException:
 oc(['patch','job',NAME,'-n','kaas-demo','--type=json','-p',json.dumps([{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'replace','path':'/spec/suspend','value':True}])],check=False)
 save('conclusion',{'status':'INCONCLUSIVE_START_OR_WATCH_FAILURE','one_start_attempt':True,'automatic_retries':0,'Kafka_requests':0,'topic_value_bytes':0});raise
save('Job-terminal',j);assert len(pods)==1;pod=pods[0];save('Pod-terminal',pod)
logs=oc(['logs','-n','kaas-demo',pod['metadata']['name'],'-c','http-tls-probe','--limit-bytes=16384'],check=False);(O/'probe.stdout.txt').write_bytes(logs.stdout)
conclusion={'status':'INCONCLUSIVE','case':'R3-02-HHOST','package_commit':PIN,'runtime_source_commit':RUNTIME,'one_start_attempt':True,'automatic_retries':0,'Kafka_requests':0,'topic_value_bytes':0,'credential_headers':0,'pod_name':pod['metadata']['name'],'pod_phase':pod['status']['phase'],'elapsed_external_seconds':round(time.monotonic()-started,3)}
try:
 assert logs.returncode==0
 cs=pod['status']['containerStatuses'][0];term=cs['state']['terminated'];message=term['message'];(O/'termination-message.json').write_text(message+'\n');result=json.loads(logs.stdout);assert result==json.loads(message);save('probe-result',result)
 conclusion.update(observed_client_status=result.get('status'),observed_client_reason=result.get('reason'),observed_phase_events=result.get('events',[]),client_elapsed_ms=result.get('elapsed_ms'),stdout_termination_match=True,actual_imageID=cs['imageID'],actual_SCC=pod['metadata'].get('annotations',{}).get('openshift.io/scc'),source_lock_sha256=result.get('source_lock_sha256'))
 assert result['schema']=='kaas-r3-http-tls-result/v1'and result['status']=='HTTP_TLS_BOUNDARY_OBSERVED'and result['reason']=='PAIRED_CONTROLS_AND_TYPED_REJECTION'
 assert result['case']=='R3-02-HHOST'and result['run_id']==armed['run_id']and result['source_resource_commit']==RUNTIME and result['profile_sha256']==approval
 assert result['source_lock_sha256']==hashlib.sha256((B/'source/source-lock.json').read_bytes()).hexdigest()
 assert result['Kafka_requests']==result['topic_value_bytes']==result['credential_headers']==0 and result['elapsed_ms']<90000
 assert [(e['phase'],e['outcome'])for e in result['events']]==[('positive_before','HTTP_TLS_OK'),('negative','X509_HOSTNAME_MISMATCH'),('positive_after','HTTP_TLS_OK')]
 assert all(e['http_client_invocations']==1 and e['Kafka_requests']==e['credential_headers']==0 for e in result['events'])
 for e in [result['events'][0],result['events'][2]]:assert e['status']==404 and e['error_code']==1404 and e['peer_ip']==binding['address']and e['tls_version']in ['tls1.2','tls1.3']
 assert result['events'][1]['status']==0 and result['events'][1]['error_code']==1311
 assert pod['status']['phase']=='Succeeded'and term['exitCode']==0 and term['reason']=='Completed'and cs['restartCount']==0 and cs['imageID'].endswith(armed['runtime_image_reference'].split('@')[1])
 conclusion.update(status='PASS_SCOPED_HHOST',HTTP_client_invocations=3,negative_invocations=1,ephemeral_result_file='Written by supervisor; not independently read after exit.')
except Exception as error:conclusion['classification_limitation']=str(error)if isinstance(error,RuntimeError)else type(error).__name__
save('conclusion',conclusion);print('HHOST single attempt finished',conclusion['status'],flush=True)
