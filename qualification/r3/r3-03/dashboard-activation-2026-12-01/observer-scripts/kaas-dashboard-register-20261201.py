assert json.loads((O/'readiness-gate.json').read_text())['status']=='PASS_FOR_NINE_RECORDING_RULES_ONLY'
assert not globals().get('DASHBOARD_BOOTSTRAP_STARTED',False),'bootstrap_already_attempted'
ACTIVATION='a7470afbeeb781f108efa3cb4fafc5979a4187f5'
assert subprocess.check_output(['git','rev-parse','origin/main'],cwd=G).decode().strip()==ACTIVATION
Brel='gitops/registration-candidates/dashboard-recordings/'
def published(name):return subprocess.check_output(['git','show',ACTIVATION+':'+Brel+name],cwd=G).decode()
boot=list(yaml.safe_load_all(published('controller-rbac.yaml')))+[yaml.safe_load(published('project.yaml'))]
app=yaml.safe_load(published('application.yaml.template').replace('${ACTIVATION_COMMIT}',ACTIVATION));assert app['spec']['source']['targetRevision']==ACTIVATION and 'automated'not in app['spec']['syncPolicy']and not app['metadata'].get('finalizers')
for filename in ['broker.yaml.disabled','evidence-platform.yaml.disabled']:
 path='packaging/r3-maintenance-offline/monitoring/'+filename
 assert subprocess.check_output(['git','show',ACTIVATION+':'+path],cwd=G)==subprocess.check_output(['git','show','8dffad4b5271c31e25f09d9ceac0dd034452947a:'+path],cwd=G)
assert jobs()==json.loads((O/'client-Jobs-before.json').read_text())
latest=get('kafka','kaas-kafka','kaas-dev');assert latest['spec']==observed['Kafka']['spec']and any(c['type']=='Ready'and c['status']=='True'for c in latest['status']['conditions'])
# Final normal scrape readiness; no synthetic metric/test injection.
current_up=query('prewrite-up','up'+selector);assert len(current_up)==3 and all(float(s['value'][1])==1 for s in current_up)
DASHBOARD_BOOTSTRAP_STARTED=True;created=[]
save('bootstrap-write-intent',{'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'activation_commit':ACTIVATION,'original_rule_commit':'8dffad4b5271c31e25f09d9ceac0dd034452947a','objects':[{'kind':x['kind'],'metadata':x['metadata']}for x in boot+[app]],'sync_or_direct_rule_apply_yet':False,'deletion_or_notification_change':False})
for obj in boot+[app]:
 kind=obj['kind'];ns=obj['metadata']['namespace'];name=obj['metadata']['name'];resource={'Role':'roles','RoleBinding':'rolebindings','AppProject':'appprojects.argoproj.io','Application':'applications.argoproj.io'}[kind]
 assert get(resource,ns,name,optional=True)is None,'bootstrap_identity_collision'
 if kind=='Role':assert all('delete'not in r['verbs']and r['resources']==['prometheusrules']and r['apiGroups']==['monitoring.coreos.com']for r in obj['rules'])
 args=['create','-f','-','-o','json'];operations.append({'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'action':'CREATE_BOOTSTRAP_INTENT','kind':kind,'namespace':ns,'name':name});save('operations',operations)
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','--cache-dir=/tmp/kaas-dashboard-oc-cache']+args,input=json.dumps(obj).encode(),env=ENV,capture_output=True,pass_fds=(fd,),timeout=25)
 assert p.returncode==0,'bootstrap_create_failed_'+kind
 result=json.loads(p.stdout);created.append({'kind':kind,'metadata':meta(result)});save('bootstrap-created',created)
 save('created-'+kind+'-'+ns+'-'+name,{'kind':kind,'metadata':meta(result),'spec':result.get('spec'),'rules':result.get('rules'),'roleRef':result.get('roleRef'),'subjects':result.get('subjects')})
# Verify exact named write capability and continued deletion denial.
perms=[]
for ns,name in [('kaas-kafka','kaas-dashboard-broker'),('kaas-demo','kaas-dashboard-evidence-platform')]:
 for verb,target,want in [('create','prometheusrules.monitoring.coreos.com',True),('update','prometheusrules.monitoring.coreos.com/'+name,True),('patch','prometheusrules.monitoring.coreos.com/'+name,True),('patch','prometheusrules.monitoring.coreos.com/unrelated-rule',False),('delete','prometheusrules.monitoring.coreos.com/'+name,False)]:
  p=oc(['auth','can-i',verb,target,'-n',ns,'--as='+sa],check=False);allowed=p.stdout.decode().strip()=='yes';perms.append({'namespace':ns,'verb':verb,'target':target,'allowed':allowed,'expected':want});assert allowed==want,'unexpected_controller_authority'
save('controller-permissions-after-grant',perms)
assert jobs()==json.loads((O/'client-Jobs-before.json').read_text())
save('registration-result',{'status':'REGISTERED_MANUAL_PINNED_NOT_YET_SYNCED','activation_commit':ACTIVATION,'new_bootstrap_objects':len(created),'automatic_sync':False,'prune':False,'live_tests_or_Kafka_data':0,'four_client_Jobs_unchanged_suspended':True,'delete_authority_granted':False,'direct_rule_apply':False})
print('Registered newmanualpinnedApplication/AppProject;4narrowRBACobjects;controllerwritesnamedrulesonly,deleteandunrelatedpatchdenied;nosyncyet.',flush=True)
