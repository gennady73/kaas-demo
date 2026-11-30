jobname=NAME
for attempt in range(8):
 j=get('job','kaas-demo',jobname)
 if any(c['type'] in ['Complete','Failed'] and c['status']=='True' for c in j.get('status',{}).get('conditions',[])):break
 time.sleep(2)
else:raise RuntimeError('Job_terminal_condition_not_observed')
save('new-job-controller-terminal',j)
if j['spec']['suspend'] is False:
 patch=[{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'test','path':'/spec/suspend','value':False},{'op':'replace','path':'/spec/suspend','value':True}]
 oc(['patch','job',jobname,'-n','kaas-demo','--type=json','-p',json.dumps(patch)])
j=get('job','kaas-demo',jobname);assert j['spec']['suspend'] is True and j.get('status',{}).get('active',0)==0;save('new-job-suspended-final',j)
pods=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+jobname,'-o','json']).stdout)['items'];assert len(pods)==1 and pods[0]['status']['phase'] in ['Succeeded','Failed'];save('probe-pod-final',pods[0])
protected=jobs();save('protected-jobs-after',protected);assert protected==json.loads((O/'protected-jobs-before.json').read_text())
kafka=get('kafka','kaas-kafka','kaas-dev');save('kafka-after',{'metadata':{k:kafka['metadata'].get(k) for k in ['name','namespace','generation','uid']},'status':kafka.get('status')})
assert any(c['type']=='Ready' and c['status']=='True' for c in kafka['status']['conditions'])
assert kafka['metadata']['generation']==json.loads((O/'kafka-before.json').read_text())['metadata']['generation']
latest_slices=json.loads(oc(['get','endpointslices','-n','kaas-kafka','-l','kubernetes.io/service-name=kaas-dev-kafka-bootstrap','-o','json']).stdout)['items']
latest_pods=json.loads(oc(['get','pods','-n','kaas-kafka','-l','strimzi.io/name=kaas-dev-kafka','-o','json']).stdout)['items']
latest_brokers=[{'name':p['metadata']['name'],'uid':p['metadata']['uid'],'labels':p['metadata']['labels'],'phase':p['status']['phase'],'conditions':p['status'].get('conditions',[])} for p in latest_pods]
witness=pin_contract.revalidate_backend_pin(armed['backend_pin'],latest_slices,latest_brokers,int(time.time()))
save('backend-postrun-verification',{'status':'MATCH','original_pin':armed['backend_pin'],'witness':witness,'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
conclusion=json.loads((O/'conclusion.json').read_text())
conclusion.update(source_commit=PIN,protected_jobs_unchanged=True,all_four_client_jobs_suspended=True,new_probe_job_suspended=True,one_Pod_only=True,kafka_ready_after=True,kafka_generation_unchanged=True,backend_revalidated_after=True,automatic_retries=0,deletion_policy_changed=False,external_notifications=False)
save('conclusion',conclusion)
save('registry-policy-preservation',{'probe_Registry_API_requests':0,'configuration_changes':0,'selected_policy':'KEEP_DELETION_DISABLED','effective_flags_reference':'../../r3-06/denied-delete-followup-2026-11-30/result.json','note':'Prior same-day effective false flags retained; no fresh Registry dynamic-property query'})
now=datetime.datetime.now(datetime.timezone.utc);copy='docs/reviews/'+armed['run_id']+'-2026-11-30/'
save('custody',{'exported_utc':now.isoformat(),'retain_until_at_least_utc':(now+datetime.timedelta(days=7)).isoformat(),'sandbox':'Retain completed probe Job/Pod and scoped resources; no TTL/automatic cleanup','second_copy':copy,'secrets_exported':False})
record=json.loads((O/'authorized-run-record.json').read_text());record['second_copy']=copy;save('authorized-run-record',record)
print('CLOSEOUT',conclusion['status'],'Job suspended; protected Jobs unchanged; backend MATCH',flush=True)
