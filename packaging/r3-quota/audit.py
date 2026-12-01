#!/usr/bin/env python3
"""Independent finite quota diagnostic evidence join; no live or credential IO."""
import argparse,hashlib,importlib.util,json,math,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
s=importlib.util.spec_from_file_location('journal_check',ROOT/'operations/qualification_offline.py');q=importlib.util.module_from_spec(s);s.loader.exec_module(q)
ROLES=['A1','A2','Bp','Ac','Bc'];PHASES=[('baseline',45000,65000),('producer',65000,125000),('recovery',125000,145000),('consumer',145000,175000),('post',175000,200000),('tail',200000,240000)]
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate_json_key')
  d[k]=v
 return d
def loads(s):return json.loads(s,object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in()).throw(ValueError('nonfinite')))
def read(p):return loads(Path(p).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def integer(x):
 if type(x)is not int or x<0:raise ValueError('invalid_unsigned_integer')
 return x
def p95(values):
 if not values or any(type(x)not in(int,float)or not math.isfinite(x)or x<0 for x in values):raise ValueError('invalid_latency')
 return sorted(values)[math.ceil(.95*len(values))-1]
def max10(times):
 values=sorted(times);left=0;largest=0
 for right,t in enumerate(values):
  while t-values[left]>=10000:left+=1
  largest=max(largest,right-left+1)
 return largest*1000

def traces(log):
 output={kind:[]for kind in ['DELIVERY','THROTTLE','BACKLOG','RESULT']}
 for line in log.splitlines():
  if 'source=console'not in line or 'R305_'not in line:continue
  match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',line)
  if not match:raise ValueError('unparsed_console_evidence')
  message=loads(match.group(1));prefix,body=message.split(' ',1);kind=prefix.removeprefix('R305_')
  if kind not in output:raise ValueError('unexpected_trace_kind')
  output[kind].append(loads(body))
 return output

def identify(rid,p):
 for role in ['A1','A2','Bp']:
  topic=p['topic_B']if role=='Bp'else p['topic_A'];prefix=p['run_id']+'-'+role+'/'+topic+'/'
  if not rid.startswith(prefix):continue
  parts=rid[len(prefix):].split('/')
  if len(parts)!=2 or not all(re.fullmatch('0|[1-9][0-9]*',v)for v in parts):raise ValueError('record_identity')
  seq,offered=map(int,parts)
  if seq>=(993 if role=='Bp' else 1500)or offered>=240000:raise ValueError('record_budget')
  return role,topic,seq,offered
 raise ValueError('foreign_record')
def expected_checksum(rid,plan_hash):
 value=(sha(('r305|'+plan_hash+'|'+rid).encode())*16)[:1000].encode();return sha(value)

def audit(directory):
 E=Path(directory);p=read(E/'plan.json');r=read(E/'runtime.json');ph=sha((E/'plan.json').read_bytes());assert r['plan_sha256']==ph
 assert r['execution_authorized']is True and r['deployment_authorized']is True and r['deletion_enabled']is False and r['external_notifications_enabled']is False
 logs=traces((E/'client.log').read_text());results={x['role']:x for x in logs['RESULT']};assert set(results)==set(ROLES)and len(logs['RESULT'])==5
 producer={};receipts={};commits={};counts={};b_latencies=[]
 for role in ROLES:
  result=results[role];assert result['status']=='ROLE_FINISHED_REQUIRES_EXTERNAL_AUDIT'and result['stage']=='complete'and result['close_complete']is True
  assert integer(result['elapsed_ms'])<295000
  for key in ['admitted','acknowledged','received','committed','skipped_slots']:integer(result[key])
  events=q.read_journal(E/(role+'.jsonl'),p['run_id']+'-'+role,ph,result['journal_seal']);last=-1;seen={}
  for e in events:
   assert integer(e['elapsed_ms'])>=last and e['elapsed_ms']<285000 and e['durable']is True;last=e['elapsed_ms'];kind=e['type']
   if role in ['A1','A2','Bp']:
    rid=e['id'];owner,topic,seq,offered=identify(rid,p);assert owner==role and e['topic']==topic
    state=producer.setdefault(rid,{});assert kind not in state
    if kind=='intent':assert e['value_bytes']==1000 and e['checksum']==expected_checksum(rid,ph)and e['elapsed_ms']>=offered
    else:assert kind=='ack'and'intent'in state and integer(e['partition'])==0 and integer(e['offset'])>=p['baseline_B'if role=='Bp'else'baseline_A']
    state[kind]=e
   else:
    prefix=p['run_id']+'-'+role+'/';assert e['id'].startswith(prefix);rid=e['id'][len(prefix):];owner,topic,seq,offered=identify(rid,p);assert (owner=='Bp')==(role=='Bc')and e['topic']==topic and integer(e['partition'])==0
    if kind=='receipt':
     assert rid not in receipts and e['value_bytes']==1000 and e['checksum']==expected_checksum(rid,ph);receipts[rid]=e
     if role=='Bc':b_latencies.append((offered,e['elapsed_ms']-offered))
    else:assert kind=='commit'and rid in receipts and rid not in commits and e['offset']==receipts[rid]['offset']+1 and e['elapsed_ms']>=receipts[rid]['elapsed_ms'];commits[rid]=e
  if role in ['A1','A2','Bp']:
   own=[rid for rid in producer if identify(rid,p)[0]==role];assert len(own)==result['admitted']==result['acknowledged']and len(own)<=(993 if role=='Bp' else 1500)
   assert sorted(identify(rid,p)[2]for rid in own)==list(range(len(own)))
   counts[role]=len(own)
  else:
   n=sum((identify(rid,p)[0]=='Bp')==(role=='Bc')for rid in receipts);assert result['received']==result['committed']==n
 assert set(producer)==set(receipts)==set(commits)and all(set(x)=={'intent','ack'}for x in producer.values())
 assert sum(counts.values())*1000<=3993000<4000000
 offset_seen=set()
 for rid,state in producer.items():
  e=state['ack'];assert e['offset']==receipts[rid]['offset'];pos=(e['topic'],e['offset']);assert pos not in offset_seen;offset_seen.add(pos)
 for topic,roles,baseline in [(p['topic_A'],['A1','A2'],p['baseline_A']),(p['topic_B'],['Bp'],p['baseline_B'])]:
  offsets=sorted(s['ack']['offset']for rid,s in producer.items()if identify(rid,p)[0]in roles);assert offsets==list(range(baseline,baseline+len(offsets)))
  final=read(E/'final-offsets.json')[topic];assert integer(final['members'])==0 and final['committed']==final['log_end']==baseline+len(offsets)and final['log_start']<=baseline
 deliveries={d['id']:d for d in logs['DELIVERY']};assert len(deliveries)==len(logs['DELIVERY'])==len(producer)
 for rid,d in deliveries.items():
  role,topic,seq,offered=identify(rid,p);s=producer[rid];assert d['role']==role and d['value_bytes']==1000 and d['offered_ms']==offered and s['intent']['elapsed_ms']<=d['invoke_ms']<=d['ack_ms']<=s['ack']['elapsed_ms']and d['offset']==s['ack']['offset']
  assert integer(d['offered_ms'])>=d['scheduled_ms']and d['offered_ms']-d['scheduled_ms']<=5.001
  if role in ['A1','A2']:
   slot=(d['scheduled_ms']-65000)*2949/60000-(.25 if role=='A1'else.75);assert abs(slot-round(slot))<1e-5 and 0<=round(slot)<2949
  else:
   pieces=[(a,b,n)for name,a,b,n in [('baseline',45000,65000,163),('producer',65000,125000,245),('recovery',125000,145000,163),('consumer',145000,175000,245),('post',175000,200000,96),('tail',200000,240000,81)]if a<=d['scheduled_ms']<b];assert len(pieces)==1
   a,b,n=pieces[0];slot=(d['scheduled_ms']-a)*n/(b-a)-.5;assert abs(slot-round(slot))<1e-5 and 0<=round(slot)<n
 selected=read(E/'topology-after.json');initial=read(E/'topology-before.json');stable=True
 for topic in [p['topic_A'],p['topic_B']]:
  before=next(x for x in initial if x['topic']==topic);after=next(x for x in selected if x['topic']==topic);stable&=before['leader']==after['leader']==p['broker']and len(before['ISR'])==len(after['ISR'])==2
 positive={role:[]for role in ROLES}
 for sample in logs['THROTTLE']:
  role=sample['role'];assert role in ROLES
  expected_principal=('kaas-sbx-b'if role in ['Bp','Bc']else'kaas-sbx-a')+('-producer'if role in ['A1','A2','Bp']else'-consumer');assert sample['principal']==expected_principal
  assert all(type(sample[k])in(int,float)and math.isfinite(sample[k])and sample[k]>=0 for k in ['average_ms','maximum_ms','sample_count','sdk_monotonic_us','sdk_time_unix_seconds','elapsed_ms'])
  if integer(sample['broker_id'])==p['broker']and sample['sample_count']>0 and sample['average_ms']>0:positive[role].append(sample)
 phases={name:[latency for offered,latency in b_latencies if a<=offered<b]for name,a,b in PHASES};assert all(x>=0 for x in phases.values()for x in x)
 floor=all(len(x)>=30 for x in phases.values());baseline=p95(phases['baseline'])if phases['baseline']else None;limit=max(2*baseline,1000)if baseline is not None else None
 fair=bool(floor and all(p95(values)<=limit for values in phases.values()))
 observed_offer=max10([d['invoke_ms']for d in deliveries.values()if d['role']in ['A1','A2']]);backlogs=[b for b in logs['BACKLOG']if b['role']=='Ac'];assert len(backlogs)==1;backlog=backlogs[0]['records']*1000
 producer_positive=bool(positive['A1']or positive['A2']);consumer_positive=bool(positive['Ac']);pressure=observed_offer>655360 and backlog>2621440
 life=read(E/'lifecycle-latest.json');assert len(life['Pods'])==1 and life['job_status'].get('succeeded')==1;container=life['Pods'][0]['status']['containerStatuses'][0];terminated=container['state']['terminated'];assert integer(terminated['exitCode'])==0 and container['imageID'].endswith(r['image_reference'].split('@')[1])
 import datetime
 end=datetime.datetime.fromisoformat(terminated['finishedAt'].replace('Z','+00:00')).timestamp()*1000;elapsed=(end-r['job_start_unix_ms'])/1000;assert 0<elapsed<300
 qualified=stable and fair and producer_positive and consumer_positive and pressure
 return {'schema':'r305-diagnostic-audit/v1','status':'SCOPED_THROTTLING_AND_FAIRNESS_CRITERION_MATCHED'if qualified else'INCONCLUSIVE_SCOPED_QUOTA_DIAGNOSTIC','message_integrity':'ALL_ADMITTED_ORIGINALS_ACK_RECEIPT_COMMIT_RECONCILED','admitted_records_by_producer':counts,'total_original_value_bytes':sum(counts.values())*1000,'received_and_committed_records':len(receipts),'missing_duplicate_checksum_mismatches':0,'final_group_lag':0,'shared_broker_before_after_stable':stable,'shared_broker':p['broker'],'producer_positive_SDK_throttle':producer_positive,'consumer_positive_SDK_throttle':consumer_positive,'positive_throttle_samples':{k:len(v)for k,v in positive.items()},'maximum_observed_A_dispatch_value_bytes_in_10s':observed_offer,'A_backlog_original_value_bytes':backlog,'producer_and_consumer_pressure_envelopes_reached':pressure,'B_E2E_p95_limit_ms':limit,'B_phases':{name:{'samples':len(values),'p95_ms':p95(values)if values else None}for name,values in phases.items()},'B_phase_sample_floor_met':floor,'B_fairness_criterion_matched':fair,'whole_client_seconds':round(elapsed,3),'criterion':'Coordinator-selected existing proposed bounded diagnostic, not separately accepted productionSLO','byte_versus_request_quota_attribution':'NOT_ISOLATED_BY_COMBINED_SDK_THROTTLE; installed broker exporter lacks quota-type series','arbitrary_distinct_client_ID_scope':'NOT_TESTED; SDKdefaultclient.idrdkafka inferred from pinned source, not wire-captured','continuous_leader_churn_attestation':False,'production_SLO_or_throughput_qualified':False,'release_qualified':False}
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('directory',type=Path);args=ap.parse_args()
 try:result=audit(args.directory)
 except (AssertionError,ValueError,KeyError,TypeError,OSError)as e:ap.exit(2,'R305_EVIDENCE_INCOMPLETE:'+type(e).__name__+'\n')
 print(json.dumps(result,indent=2))
