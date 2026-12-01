"""One-off read-only reconciliation of this incomplete eight-record attempt."""
import datetime,hashlib,importlib.util,json
from pathlib import Path
E=Path(__file__).resolve().parents[1];ROOT=E.parents[3]
s=importlib.util.spec_from_file_location('audit',ROOT/'packaging/r3-payload-runtime/audit_run.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
r=a.read(E/'runtime.json');c=a.read(E/'completion.json');o=a.read(E/'observation.json');plan=a.expected(r['profile']);assert plan==a.read(E/'plan.json')
assert c['plan_sha256']==plan['plan_sha256']==r['expected_plan_sha256']
assert c['binary_sha256']==r['expected_binary_sha256']and c['source_manifest_sha256']==r['expected_source_manifest_sha256']
raw=(E/'completion.json').read_bytes();assert o['completion_receipt']=={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
assert o['container_image_id'].endswith(r['image_reference'].split('@')[1])
assert o['client_Pod_count']==1 and o['client_exit_code']==108 and o['job_complete']is False
assert c['close_complete']is True and c['elapsed_ms']<295000
elapsed=(a.utc(o['client_finished_UTC']).timestamp()*1000-r['job_start_unix_ms'])/1000;assert 0<elapsed<300
before=a.read(E.parent/'runtime-preparation-2026-12-01/four-Jobs-before.json');after=a.read(E/'original-four-Jobs-final.json');assert before==after
assert all(j['suspend']is True and j['active']==0 for j in after)
events=a.q.read_journal(E/'journal.jsonl',plan['run_id'],plan['plan_sha256'],c['journal_seal']);assert len(events)==24
states={record['id']:{}for record in plan['records']};records={record['id']:record for record in plan['records']};last=-1;offsets=set()
for e in events:
 assert e['id']in states and e['durable']is True and type(e['elapsed_ms'])is int and last<=e['elapsed_ms']<295000
 last=e['elapsed_ms'];record=records[e['id']];state=states[e['id']];kind=e['type'];assert e['topic']==record['topic']and kind not in state
 if kind=='intent':assert e['value_bytes']==record['value_bytes']and e['checksum']==record['checksum']and e['elapsed_ms']<240000
 else:
  assert 'intent'in state and e['partition']==0 and type(e['offset'])is int and e['offset']>=0
  if kind=='ack':
   pos=(e['topic'],e['offset']);assert pos not in offsets;offsets.add(pos)
  elif kind=='receipt':assert 'ack'in state and e['offset']==state['ack']['offset']and e['value_bytes']==record['value_bytes']and e['checksum']==record['checksum']
  elif kind=='commit':assert 'receipt'in state and e['offset']==state['receipt']['offset']+1
  else:raise ValueError('unknown event')
 state[kind]=e
rows=[]
for rid,state in states.items():
 record=records[rid];assert {'intent','ack'}<=set(state)
 if record['purpose']=='control':assert set(state)=={'intent','ack','receipt','commit'}and state['ack']['offset']==8
 else:assert set(state)=={'intent','ack'}and state['ack']['offset']==9
 final=o['final'][record['topic']];initial=o['initial'][record['topic']]
 assert initial=={'log_start':8,'log_end':8,'committed':8,'members':0}
 assert final=={'log_start':8,'log_end':10,'committed':9,'members':0}
 rows.append({'id':rid,'topic':record['topic'],'value_bytes':record['value_bytes'],'ack_offset':state['ack']['offset'],'received':'receipt'in state,'committed':'commit'in state,'broker_offset_within_retained_log_range':final['log_start']<=state['ack']['offset']<final['log_end']})
assert c['driver']['attempted']==8 and c['driver']['acknowledged']==8 and c['driver']['received']==4 and c['driver']['committed']==4
result={'status':'INCOMPLETE_PAYLOAD_RECONCILIATION','run_id':plan['run_id'],'original_records':8,'original_value_bytes':8392608,'acknowledged':8,'received_and_committed':4,'received_value_bytes':4000,'unconsumed_boundary_records':4,'unconsumed_boundary_value_bytes':8388608,'missing_acknowledgements':0,'duplicate_journal_receipts':0,'checksum_mismatches_among_received_records':0,'all_ack_offsets_in_retained_log_range':True,'unconsumed_raw_bytes_verified':False,'group_lag_each_topic':1,'external_finish_minus_anchor_seconds':round(elapsed,3),'runtime_completion_elapsed_ms':c['elapsed_ms'],'client_exit_code':108,'durable_completion_and_journal_export_hashes_verified':True,'all_four_original_Jobs_unchanged_suspended':True,'retry_performed':False,'payload_qualification_pass':False,'data_loss_claim':'No evidence of broker loss from this metadata join; four acknowledged boundary values were not consumed or raw-byte verified. Retention still expires normally.','rows':rows}
(E/'message-offset-reconciliation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='rows'},indent=2))
