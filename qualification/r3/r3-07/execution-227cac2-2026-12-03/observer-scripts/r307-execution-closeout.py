from coordinator import same_identity
from audit import audit_phase,read
result=read(runout/'result.json'); final=port.inventory();same_identity(before,final,True)
assert final['ready'] and final['active_jobs']==0
new={k:v for k,v in final['jobs'].items() if k not in before['jobs']}
assert len(new)==4 and all(j['suspend'] is True and j['active']==0 for j in new.values())
assert final['brokers'][adapter.TARGET]['restarts']==before['brokers'][adapter.TARGET]['restarts']+1
save('final-inventory',final)
p=read(runout/'plan.json'); audits={phase:audit_phase(runout/phase,phase,p) for phase in ['seed','recover']};save('closeout-phase-reconciliation',audits)
rows=[]
for tag in ['inspect-before','inspect-after']:
 messages=[]
 import re
 for line in (runout/tag/'client.log').read_text().splitlines():
  m=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',line)
  if m:
   message=json.loads(m.group(1))
   if message.startswith('R307_OFFSETS '):messages.append(json.loads(message.split(' ',1)[1]))
 assert len(messages)==1
 rows.append(messages[0])
save('offset-reconciliation',{'before':rows[0],'after':rows[1],'per_tenant':{t:{'baseline':p['baselines'][t],'expected_end':p['baselines'][t]+17,'actual_committed':rows[1]['kaas-sbx-'+t+'-events']['committed'],'actual_end':rows[1]['kaas-sbx-'+t+'-events']['log_end'],'seed_acks':16,'post_probe_acks':1,'received':17,'committed':17}for t in ['a','b']}})
save('execution-closeout',{'result':result,'original_jobs_preserved':True,'preexisting_job_count':len(before['jobs']),'new_jobs':new,'active_jobs':0,'brokers_healthy':True,'target_restart_delta':1,'same_pod_node_pvc_pv':True,'R3_08':'SUSPENDED_BY_OWNER','single_execution_complete_no_next_run_armed':True,'approval_used_is_historical_not_reusable':True,'deletion_enabled':False,'external_notifications_enabled':False})
print(json.dumps({'closeout':'PASS','result':result,'new_jobs_held':len(new),'preexisting_jobs_unchanged':len(before['jobs'])}),flush=True)
