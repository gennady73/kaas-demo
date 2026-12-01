#!/usr/bin/env python3
"""Independent local payload/evidence/offset join. No network or credential IO."""
import argparse,datetime,hashlib,importlib.util,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('qualification',ROOT/'operations/qualification_offline.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
TOPICS=['kaas-sbx-a-events','kaas-sbx-a-audit','kaas-sbx-b-events','kaas-sbx-b-audit']
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate_json_key')
  d[k]=v
 return d
def read(path):return json.loads(Path(path).read_text(),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in()).throw(ValueError('nonfinite')))
def canonical(d):return json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def expected(profile):
 if profile.get('schema')!='r3-payload-offline/v1' or not re.fullmatch(r'r3-payload-[A-Za-z0-9_-]{1,40}',profile.get('run_id','')):raise ValueError('profile_identity')
 q.disabled(profile);seed=q.integer(profile['seed']);records=profile['records']
 if seed>0xffffffff or len(records)!=8 or profile['content']!='seeded_ascii' or profile['maximum_total_seconds']!=300 or profile['send_cutoff_seconds']!=240 or profile['maximum_original_value_bytes']!=10000000:raise ValueError('profile_bounds')
 for topic in TOPICS:
  rows=[r for r in records if r['topic']==topic]
  if len(rows)!=2 or rows!=[{'topic':topic,'purpose':'control','value_bytes':1000},{'topic':topic,'purpose':'boundary','value_bytes':2097152}]:raise ValueError('profile_topic_sizes')
 compiled=[];alphabet=b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';mask=0xffffffff
 for i,row in enumerate(records):
  size=q.integer(row['value_bytes']);rid=f'{profile["run_id"]}/{row["topic"]}/r3-payload/{i}';state=2166136261
  for char in f'{seed}:{rid}':state=((state^ord(char))*16777619)&mask
  state=state or 1;digest=hashlib.sha256();chunk=bytearray()
  for _ in range(size):
   state^=(state<<13)&mask;state^=state>>17;state^=(state<<5)&mask;state&=mask
   chunk.append(alphabet[(state*62)//4294967296])
   if len(chunk)==4096:digest.update(chunk);chunk.clear()
  digest.update(chunk);compiled.append({'id':rid,'sequence':i,**row,'checksum':digest.hexdigest()})
 plan={'schema':'r3-payload-plan/v1','mode':'OFFLINE_ONLY','execution_enabled':False,'deployment_enabled':False,'workloads_enabled':False,'run_id':profile['run_id'],'seed':seed,'content':'seeded_ascii','generator':'preflight-core-ascii-xorshift32/fnv1a-record-seed-v1','maximum_total_seconds':300,'send_cutoff_seconds':240,'maximum_original_value_bytes':10000000,'planned_original_value_bytes':sum(r['value_bytes']for r in compiled),'records':compiled}
 plan['plan_sha256']=sha(canonical(plan).encode());return plan

def utc(s):
 if not isinstance(s,str):raise ValueError('UTC_required')
 d=datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
 if d.tzinfo is None or d.utcoffset()!=datetime.timedelta(0):raise ValueError('UTC_required')
 return d

def audit(runtime,completion,journal,observed,completion_bytes):
 plan=expected(runtime['profile']);run=plan['run_id']
 if runtime.get('schema')!='r3-payload-runtime/v1' or runtime.get('mode')!='ONE_BOUNDED_PAYLOAD_RUN' or not re.fullmatch(r'image-registry\.openshift-image-registry\.svc:5000/kaas-demo/[A-Za-z0-9_-]+@sha256:[a-f0-9]{64}',runtime.get('image_reference','')):raise ValueError('runtime_identity')
 if observed.get('mode')not in ['SYNTHETIC_OFFLINE_ONLY','RECORDED_LIVE_CANDIDATE']:raise ValueError('observation_mode')
 if runtime['expected_plan_sha256']!=plan['plan_sha256'] or completion['plan_sha256']!=plan['plan_sha256'] or completion['run_id']!=run or completion['binary_sha256']!=runtime['expected_binary_sha256'] or completion['source_manifest_sha256']!=runtime['expected_source_manifest_sha256']:raise ValueError('runtime_completion_pins')
 if runtime['execution_authorized']is not True or runtime['deployment_authorized']is not True or runtime['deletion_enabled']is not False or runtime['external_notifications_enabled']is not False or q.integer(runtime['application_retries'])!=0:raise ValueError('run_authority')
 if completion['schema']!='r3-payload-completion/v1' or completion['close_complete']is not True or completion['runtime_acceptance']!='REQUIRES_EXTERNAL_AUDIT':raise ValueError('runtime_closure')
 driver=completion['driver']
 if driver['status']!='DRIVER_COMPLETE_REQUIRES_EXTERNAL_AUDIT' or any(q.integer(driver[k])!=8 for k in ['attempted','acknowledged','received','committed']) or q.integer(driver['expected_records'])!=8 or q.integer(driver['expected_value_bytes'])!=8392608:raise ValueError('runtime_incomplete')
 if q.integer(completion['elapsed_ms'])>=295000:raise ValueError('runtime_deadline')
 if observed['schema']!='r3-payload-observation/v1' or observed['run_id']!=run or observed['client_exit_code']!=0 or type(observed['client_exit_code'])is not int or observed['job_complete']is not True or q.integer(observed['client_Pod_count'])!=1:raise ValueError('external_process_lifecycle')
 if observed['four_old_Jobs_unchanged_suspended']is not True or observed['image_reference']!=runtime['image_reference']:raise ValueError('external_preservation_or_image')
 if observed['completion_receipt']['sha256']!=sha(completion_bytes) or q.integer(observed['completion_receipt']['bytes'])!=len(completion_bytes):raise ValueError('completion_export_mismatch')
 start=utc(observed['client_started_UTC']);finish=utc(observed['client_finished_UTC']);anchor=q.integer(runtime['job_start_unix_ms'])/1000
 if finish<start or start.timestamp()<anchor or finish.timestamp()-anchor>300:raise ValueError('external_whole_job_deadline')
 expected_digest=runtime['image_reference'].rsplit('@',1)[-1]
 if not isinstance(observed['container_image_id'],str)or not observed['container_image_id'].endswith(expected_digest):raise ValueError('container_image_digest')
 events=q.read_journal(journal,run,plan['plan_sha256'],completion['journal_seal'])
 final=observed['final'];initial=observed['initial']
 if set(initial)!=set(TOPICS)or set(final)!=set(TOPICS):raise ValueError('external_group_set')
 for topic in TOPICS:
  a=initial[topic];b=final[topic]
  for k in ['log_start','log_end','members']:q.integer(a[k])
  if a['members']!=0 or a['log_start']>a['log_end']or not(a['committed']==a['log_end']and type(a['committed'])is int or a['committed']is None and a['log_start']==a['log_end']):raise ValueError('baseline_not_quiescent_caught_up')
  if q.integer(b['log_end'])!=a['log_end']+2 or q.integer(b['committed'])!=a['log_end']+2:raise ValueError('unexpected_offset_delta')
 joined=q.reconcile(plan,events,final)
 if joined['status']!='OFFLINE_METADATA_LEDGER_COMPLETE' or len(events)!=32:raise ValueError('message_ledger_incomplete')
 return {'status':'PAYLOAD_EVIDENCE_MATCHED','scope':'Supplied pinned runtime,journal,raw-byte checksum metadata and external lifecycle/offset observations;not independently authenticated by this local tool','mode':observed['mode'],'live_acceptance':'NOT_ASSESSED_BY_LOCAL_TOOL','expected_records':8,'original_value_bytes':8392608,'four_2MiB_receipts':sum(e['type']=='receipt'and e.get('value_bytes')==2097152 for e in events),'missing_or_unresolved_or_duplicate_records':0,'external_whole_job_seconds':finish.timestamp()-anchor,'release_qualified':False,'producer_retries':0,'all_four_old_client_Jobs_preserved':True}
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ['runtime','completion','journal','observation']:ap.add_argument('--'+name,required=True,type=Path)
 a=ap.parse_args()
 try:result=audit(read(a.runtime),read(a.completion),a.journal,read(a.observation),a.completion.read_bytes())
 except (ValueError,KeyError,TypeError,OSError)as e:ap.exit(2,'r304_evidence_invalid:'+type(e).__name__+'\n')
 print(json.dumps(result,indent=2))
