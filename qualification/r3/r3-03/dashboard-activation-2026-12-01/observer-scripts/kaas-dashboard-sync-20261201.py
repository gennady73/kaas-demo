assert json.loads((O/'Argo-pre-sync-comparison.json').read_text())['status']=='EXPECTED_TWO_RECORDING_RESOURCES_ONLY'
assert not globals().get('DASHBOARD_SYNC_ATTEMPTED',False),'sync_already_attempted'
assert jobs()==json.loads((O/'client-Jobs-before.json').read_text())
a=get('applications.argoproj.io','openshift-gitops','kaas-dashboard-recordings')
assert a['spec']['source']['targetRevision']==ACTIVATION and not a['spec'].get('syncPolicy',{}).get('automated')and not a.get('operation')
assert a['status']['sync']['revision']==ACTIVATION and a['status']['sync']['status']=='OutOfSync'
operation={'initiatedBy':{'username':'admin'},'retry':{'limit':0},'sync':{'revision':ACTIVATION,'prune':False,'syncStrategy':{'apply':{'force':False}},'syncOptions':['FailOnSharedResource=true'],'resources':[{'group':'monitoring.coreos.com','kind':'PrometheusRule','name':n}for n in ['kaas-dashboard-broker','kaas-dashboard-evidence-platform']]}}
patch=[{'op':'test','path':'/metadata/uid','value':a['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':a['metadata']['resourceVersion']},{'op':'test','path':'/spec/source/targetRevision','value':ACTIVATION},{'op':'add','path':'/operation','value':operation}]
save('manual-sync-request',{'resource':'openshift-gitops/kaas-dashboard-recordings','patch':patch,'automatic_sync':False,'prune':False,'force':False,'retry_limit':0,'scope':'Exactly two recording-only PrometheusRules;no workloads/routes/alerts'})
DASHBOARD_SYNC_ATTEMPTED=True
args=['patch','applications.argoproj.io','kaas-dashboard-recordings','-n','openshift-gitops','--type=json','-p',json.dumps(patch),'-o','json']
p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','--cache-dir=/tmp/kaas-dashboard-oc-cache']+args,env=ENV,capture_output=True,pass_fds=(fd,),timeout=25)
operations.append({'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'action':'REQUEST_ONE_MANUAL_ARGO_SYNC','name':'kaas-dashboard-recordings','source_commit':ACTIVATION,'prune':False,'force':False,'retry_limit':0,'exit_code':p.returncode});save('operations',operations)
assert p.returncode==0,'manual_sync_request_failed';response=json.loads(p.stdout);save('manual-sync-request-receipt',{'metadata':meta(response),'operation':response.get('operation'),'source':response['spec']['source']})
limit=time.monotonic()+120;polls=[]
while time.monotonic()<limit:
 a=get('applications.argoproj.io','openshift-gitops','kaas-dashboard-recordings');s=a.get('status',{});op=s.get('operationState',{});row={'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'metadata':meta(a),'sync':s.get('sync'),'health':s.get('health'),'operation_phase':op.get('phase'),'message':op.get('message'),'conditions':s.get('conditions',[])};polls.append(row);save('manual-sync-observations',polls)
 assert not a['spec'].get('syncPolicy',{}).get('automated')
 if op.get('phase')in ['Failed','Error']:raise RuntimeError('manual_sync_'+op['phase'])
 if op.get('phase')=='Succeeded'and s.get('sync',{}).get('status')=='Synced'and s['sync'].get('revision')==ACTIVATION and s.get('health',{}).get('status')=='Healthy':
  resources=op['syncResult']['resources'];assert len(resources)==2 and all(r['kind']=='PrometheusRule'and r.get('status')in ['Synced','SyncFailed']for r in resources)and all(r.get('status')=='Synced'for r in resources)
  save('Application-synced',{'metadata':meta(a),'spec':a['spec'],'status':s});print('SinglemanualsyncSUCCEEDED:2PrometheusRulesSyncedHealthyatimmutablewrapperpin;prune/force/retriesoff.',flush=True);break
 print('NormalArgo reconciliation',op.get('phase'),s.get('sync',{}).get('status'),flush=True);time.sleep(6)
else:raise RuntimeError('manual_sync_completion_deadline')
