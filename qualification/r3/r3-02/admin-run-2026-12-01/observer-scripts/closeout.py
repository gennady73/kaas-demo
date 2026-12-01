"""Observer stage; requires explicit memory-only session globals. Never auto-dispatched."""
for n in range(8):
 j=get('job','kaas-demo',NAME)
 if any(c['type']in['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[])):break
 time.sleep(2)
else:raise RuntimeError('terminal_Job_controller_not_observed')
save('Job-controller-terminal',j)
if j['spec']['suspend']is False:oc(['patch','job',NAME,'-n','kaas-demo','--type=json','-p',json.dumps([{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'replace','path':'/spec/suspend','value':True}])])
j=get('job','kaas-demo',NAME);save('Job-suspended-final',j);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
before=json.loads((O/'protected-jobs-before.json').read_text());after=jobs();save('protected-jobs-after',after);assert after==before
latest_slices=json.loads(oc(['get','endpointslices','-n','kaas-kafka','-l','kubernetes.io/service-name=kaas-dev-kafka-bootstrap','-o','json']).stdout)['items']
latest_pods=json.loads(oc(['get','pods','-n','kaas-kafka','-l','strimzi.io/name=kaas-dev-kafka','-o','json']).stdout)['items']
latest_brokers=[{'name':p['metadata']['name'],'uid':p['metadata']['uid'],'labels':p['metadata']['labels'],'phase':p['status']['phase'],'conditions':p['status'].get('conditions',[])}for p in latest_pods]
save('backend-postrun-verification',pin_contract.revalidate_backend_pin(full_pin,latest_slices,latest_brokers,int(time.time())))
k=get('kafka','kaas-kafka','kaas-dev');save('kafka-after',k);assert k['metadata']['generation']==json.loads((O/'kafka-before.json').read_text())['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions'])
conclusion=json.loads((O/'conclusion.json').read_text());conclusion.update(protected_nine_UID_RV_unchanged=True,all_four_R2_Jobs_suspended=True,new_Job_suspended=True,backend_binding_revalidated_after=True,Kafka_Ready_after=True,deletion_policy_changed=False,external_notifications=False,ephemeral_result_file='Written by reviewed supervisor; not independently read after exit.');save('conclusion',conclusion)
now=datetime.datetime.now(datetime.timezone.utc);save('custody',{'exported_UTC':now.isoformat(),'retain_until_at_least_UTC':(now+datetime.timedelta(days=7)).isoformat(),'second_copy':'docs/reviews/r3-admin-v1-r1-2026-12-01/','cleanup':'No TTL or automatic deletion; keep completed Pod/Job and export now','credentials_exported':False})
print('ADMIN closeout complete',conclusion['status'],'new Job suspended; all existing Jobs unchanged',flush=True)
