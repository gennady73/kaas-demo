# All new Jobs must already be terminal; only set suspend=true on these three.
closed=[]
for name in ['kaas-r305-meta-before-20261202q1',R305_JOB,META_POST]:
 j=get('job','kaas-demo',name);assert j.get('status',{}).get('active',0)==0 and any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[]))
 patch={'metadata':{'resourceVersion':j['metadata']['resourceVersion']},'spec':{'suspend':True}}
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','patch','job',name,'-n','kaas-demo','--type=merge','-p',json.dumps(patch),'-o','json'],env=ENV,capture_output=True,pass_fds=(fd,),timeout=20);assert p.returncode==0;a=json.loads(p.stdout);assert a['spec']['suspend']is True and a['metadata']['uid']==j['metadata']['uid'];closed.append({'metadata':meta(a),'suspended':True,'active':a.get('status',{}).get('active',0)})
save('all-new-Jobs-stopped',closed);original=jobs();assert original==json.loads((E/'four-Jobs-before.json').read_text());save('original-four-Jobs-final',original)
oldjobs={j['name']:j for j in json.loads((E/'all-jobs-before.json').read_text())};current={j['metadata']['name']:j for j in get('jobs','kaas-demo')['items']}
for name,b in oldjobs.items():
 a=current[name];assert a['metadata']['uid']==b['uid'] and a['metadata']['resourceVersion']==b['rv'] and a['spec'].get('suspend',False)==b['suspend'] and a.get('status',{}).get('active',0)==b['active']
kafter=get('kafka','kaas-kafka','kaas-dev');assert kafter['spec']==k['spec']and kafter['metadata']['generation']==k['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in kafter['status']['conditions'])
for before in json.loads((E/'broker-Pods-before.json').read_text()):
 p=get('pod','kaas-kafka',before['metadata']['name']);assert p['metadata']['uid']==before['metadata']['uid'] and p['metadata'].get('annotations',{})==before['annotations'];assert [(c['name'],c['restartCount'],c['imageID'])for c in p['status']['containerStatuses']]==[(c['name'],c['restartCount'],c['imageID'])for c in before['containers']]
for u in users:
 a=get('kafkauser','kaas-kafka',u['metadata']['name']);assert a['metadata']['uid']==u['metadata']['uid'] and a['spec']==u['spec']
assert all(j.get('status',{}).get('active',0)==0 for j in get('jobs','kaas-demo')['items'])
save('preservation',{'all_preexisting_jobs_exact_uid_rv_suspension_active_preserved':True,'preexisting_job_count':len(oldjobs),'original_four_suspended':True,'all_three_new_jobs_terminal_suspended':True,'active_jobs':0,'Kafka_spec_generation_broker_uid_restart_images_annotations_unchanged':True,'four_KafkaUser_UID_specs_quotas_unchanged':True,'deletion_enabled':False,'external_notifications_enabled':False,'automatic_retry':False,'live_data_run_attempts':1,'next_workload_armed':False})
save('metrics-after',fetchmetrics());print('ALL_JOBS_HELD_PRESERVATION_PASS',flush=True)
