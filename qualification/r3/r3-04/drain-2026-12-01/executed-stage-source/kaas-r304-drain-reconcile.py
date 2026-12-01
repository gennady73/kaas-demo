import json,hashlib,importlib.util,datetime
from pathlib import Path
G=Path('/home/gunger/Projects/kaas-solution/kaas-demo');D=G/'qualification/r3/r3-04/drain-2026-12-01';OLD=G/'qualification/r3/r3-04/bounded-run-2026-12-01'
s=importlib.util.spec_from_file_location('audit',G/'packaging/r3-payload-runtime/audit_run.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
config=a.read(D/'config.json');result=a.read(D/'runtime-result.json');plan=a.expected(a.read(OLD/'runtime.json')['profile']);assert plan==a.read(OLD/'plan.json')
oldcomp=a.read(OLD/'completion.json');original=a.q.read_journal(OLD/'journal.jsonl',plan['run_id'],plan['plan_sha256'],oldcomp['journal_seal']);drained=a.q.read_journal(D/'journal.jsonl',config['drain_run_id'],plan['plan_sha256'],result['journal_seal']);assert len(original)==24 and len(drained)==8
states={r['id']:{}for r in plan['records']};expected={r['id']:r for r in plan['records']}
for e in original:
 assert e['type']not in states[e['id']];states[e['id']][e['type']]={'capsule':'original_attempt','event':e}
last=-1
for e in drained:
 prefix=config['drain_run_id']+'/';assert e['id'].startswith(prefix);rid=e['id'][len(prefix):];record=expected[rid];state=states[rid]
 assert record['purpose']=='boundary'and e['topic']==record['topic']and e['type']in ['receipt','commit']and e['type']not in state and e['durable']is True and e['partition']==0
 assert type(e['elapsed_ms'])is int and last<=e['elapsed_ms']<250000;last=e['elapsed_ms']
 if e['type']=='receipt':assert e['offset']==state['ack']['event']['offset']==9 and e['value_bytes']==record['value_bytes']==2097152 and e['checksum']==record['checksum']
 else:assert 'receipt'in state and e['offset']==state['receipt']['event']['offset']+1==10
 state[e['type']]={'capsule':'consume_only_reconciliation','event':e}
assert all(set(v)=={'intent','ack','receipt','commit'}for v in states.values())
final=a.read(D/'final-offsets.json');assert len(final)==4
for r in final.values():assert r['members']==0 and r['committed']==r['log_end']==10 and r['log_start']<=9
life=a.read(D/'lifecycle-latest.json');assert len(life['Pods'])==1 and life['job_status'].get('succeeded')==1;status=life['Pods'][0]['status']['containerStatuses'][0];term=status['state']['terminated'];assert term['exitCode']==0 and status['imageID'].endswith(config['image_reference'].split('@')[1])
elapsed=a.utc(term['finishedAt']).timestamp()-config['job_start_unix_ms']/1000;assert 0<=elapsed<300
assert result['produced']==0 and result['received']==result['committed']==4 and result['close_complete']is True and result['stage']=='complete'
report={'status':'ORIGINAL_EIGHT_EVENTUALLY_RECONCILED','first_attempt_status_remains':'INCOMPLETE_WITHIN_ITS_300_SECOND_WINDOW','original_records':8,'original_value_bytes':8392608,'original_acknowledgements':8,'original_control_receipts_and_commits':4,'later_boundary_receipts_and_commits':4,'additional_produced_records':0,'later_boundary_received_value_bytes':8388608,'missing_original_records_after_reconciliation':0,'duplicate_receipts':0,'received_checksum_mismatches':0,'all_groups_caught_up':True,'consume_only_whole_client_seconds':round(elapsed,3),'consume_only_runtime_ms':result['elapsed_ms'],'same_native_image_as_incomplete_attempt':True,'image':config['image_reference'],'only_relevant_configuration_change':'Approved two consumerByteRate fields65536->262144; no client/native/broker changes','causal_disposition':'R3-PAYLOAD-LIVE-01 quota-envelope correction validated for retained original boundary values; fresh within-budget eight-record qualification still required','release_qualified':False,'ledger':states}
(D/'original-message-reconciliation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='ledger'},indent=2))
