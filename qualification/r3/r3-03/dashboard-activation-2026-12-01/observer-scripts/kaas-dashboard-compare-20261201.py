assert json.loads((O/'registration-result.json').read_text())['status']=='REGISTERED_MANUAL_PINNED_NOT_YET_SYNCED'
compare=[];limit=time.monotonic()+100
while time.monotonic()<limit:
 a=get('applications.argoproj.io','openshift-gitops','kaas-dashboard-recordings');status=a.get('status',{});row={'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'metadata':meta(a),'sync':status.get('sync'),'health':status.get('health'),'conditions':status.get('conditions',[]),'resources':status.get('resources',[])};compare.append(row);save('Argo-comparison-observations',compare)
 assert a['spec']['source']['targetRevision']==ACTIVATION and not a['spec'].get('syncPolicy',{}).get('automated')and not a.get('operation')
 errors=[c for c in status.get('conditions',[])if c['type'].endswith('Error')]
 if errors:raise RuntimeError('Argo_comparison_error_'+errors[0]['type'])
 resources=status.get('resources',[])
 if status.get('sync',{}).get('revision')==ACTIVATION and len(resources)==2:
  expected={('kaas-kafka','kaas-dashboard-broker'),('kaas-demo','kaas-dashboard-evidence-platform')}
  assert {(r['namespace'],r['name'])for r in resources}==expected and all(r['kind']=='PrometheusRule'and r['group']=='monitoring.coreos.com'for r in resources)
  assert status['sync']['status']=='OutOfSync'and all(r['status']=='OutOfSync'for r in resources)
  save('Argo-pre-sync-comparison',{'status':'EXPECTED_TWO_RECORDING_RESOURCES_ONLY','metadata':meta(a),'spec':a['spec'],'observed_status':status,'source_pin':ACTIVATION,'resources':resources,'new_workloads':0,'sync_requested':False});print('Argo comparisonverified:exactly2PrometheusRulesatwrappercommit,noextraresources;readyforonescopedmanualsync.',flush=True);break
 print('Waiting for normalArgo comparison',status.get('sync',{}).get('status'),flush=True);time.sleep(8)
else:raise RuntimeError('Argo_comparison_deadline')
