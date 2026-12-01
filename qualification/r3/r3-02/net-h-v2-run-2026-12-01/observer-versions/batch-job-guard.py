# Same exact named UID/resourceVersion/suspension guard, two read-only list calls.
# No new resource selectors, watches, retry behavior or stored-resource changes.
def jobs():
 inventory={}
 for namespace in ['kaas-demo','kaas-r3-negative-peer']:
  for job in get('jobs',namespace)['items']:inventory[(namespace,job['metadata']['name'])]=job
 result=[]
 for name in JOBS:
  namespace='kaas-r3-negative-peer' if name=='kaas-r3-net-k-negative-v1' else 'kaas-demo'
  d=inventory[(namespace,name)];x={'name':name,'uid':d['metadata']['uid'],'resourceVersion':d['metadata']['resourceVersion'],'suspend':d['spec'].get('suspend'),'active':d.get('status',{}).get('active',0)}
  assert x['suspend']is True and x['active']==0
  result.append(x)
 return result
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
save('collector-guard-batching',{'status':'SAME_EXACT_18_NAMED_JOB_UID_RV_SUSPENSION_GUARD','method':'Two namespace-scoped read-only Job lists per guard instead of18individual GETs','purpose':'Bound API requests/collector latency without reducing fields or protected Job scope','resource_changes':False})
print('Exact18Job guard batched without weakening; no workloads',flush=True)
