# Suspend only the three new, already terminal qualification Jobs; never touch originals.
new_names=['kaas-r304-offset-before-20261201','kaas-r304-payload-20261201-1646','kaas-r304-offset-after-20261201'];stops=[]
for name in new_names:
 j=get('job','kaas-demo',name);assert j.get('status',{}).get('active',0)==0 and any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[])),'JOB_NOT_TERMINAL'
 patch={'metadata':{'resourceVersion':j['metadata']['resourceVersion']},'spec':{'suspend':True}}
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','patch','job',name,'-n','kaas-demo','--type=merge','-p',json.dumps(patch),'-o','json'],env=ENV,capture_output=True,pass_fds=(fd,),timeout=20);assert p.returncode==0
 after=json.loads(p.stdout);assert after['metadata']['uid']==j['metadata']['uid']and after['spec']['suspend']is True;stops.append({'name':name,'uid':after['metadata']['uid'],'resourceVersion':after['metadata']['resourceVersion'],'suspend':True,'active':after.get('status',{}).get('active',0),'terminal_before_suspend':True})
original=jobs();assert original==json.loads((O/'four-Jobs-before.json').read_text());(E/'original-four-Jobs-final.json').write_text(json.dumps(original,indent=2)+'\n');(E/'new-Jobs-stop-record.json').write_text(json.dumps({'Jobs':stops,'explicit_deletion':False,'automatic_retry':False},indent=2)+'\n')
k=get('kafka','kaas-kafka','kaas-dev');assert any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions']);(E/'Kafka-final-readiness.json').write_text(json.dumps({'metadata':meta(k),'conditions':k['status']['conditions']},indent=2)+'\n')
print('NEW_THREE_JOBS_SUSPENDED_ORIGINAL_FOUR_UNCHANGED',flush=True)
