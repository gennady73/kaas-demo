assert jobs()==json.loads((O/'four-Jobs-before.json').read_text())
# Refresh approved exact quota state and no-rollout contract after qualification.
exec(compile(Path('/tmp/kaas-r304-quota-verify.py').read_text(),'/tmp/kaas-r304-quota-verify.py','exec'),globals());assert A_QUOTA_READY and B_QUOTA_READY
exec(compile(Path('/tmp/kaas-r304-current-preservation.py').read_text(),'/tmp/kaas-r304-current-preservation.py','exec'),globals())
names=[DRAIN_JOB,DRAIN_OBSERVER_JOB,FRESH_JOB,FRESH_OBSERVER_JOB];rows=[]
for name in names:
 j=get('job','kaas-demo',name);assert j['spec'].get('suspend')is True and j.get('status',{}).get('active',0)==0;rows.append({'metadata':meta(j),'suspend':True,'active':0})
save('all-new-Jobs-final-suspended',rows);save('original-four-Jobs-final',jobs())
k=get('kafka','kaas-kafka','kaas-dev');assert any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions']);save('Kafka-final',{'metadata':meta(k),'conditions':k['status']['conditions']})
save('standing-authority-execution-summary',{'owner_authority':'Bounded sandbox R3-04 corrections/rebuilds/limited retests; explicit approval for two consumer quota fields and GitOps publication/sync','quota_source_commit':PUB,'new_consume_only_attempts':1,'new_fresh_eight_record_retests':1,'unused_fresh_retest_allowance':1,'new_produced_records':8,'new_original_value_bytes':8392608,'old_boundary_records_consumed_without_reproduce':4,'new_CPU_RAM_PVC_budget':False,'broker_rollout':False,'four_original_Jobs_unchanged_suspended':True,'deletion_enabled':False,'external_notifications_enabled':False,'next_workload_armed':False});print('FINAL_R304_SANDBOX_GUARDS_PASS',flush=True)
