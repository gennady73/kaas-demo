"""Local phase evidence validation; no cluster client and no live PASS by itself."""
import hashlib,importlib.util,json,re,sys
if sys.flags.optimize:raise RuntimeError("optimized Python is not supported for recovery auditing")
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('r307_journal',ROOT/'operations/qualification_offline.py');journal=importlib.util.module_from_spec(spec);spec.loader.exec_module(journal)
def uint(x):
    if type(x)is not int or not 0<=x<=9007199254740991:raise ValueError('invalid unsigned integer')
    return x
def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('duplicate key')
        out[k]=v
    return out
def loads(raw):return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in()).throw(ValueError('nonfinite JSON')))
def read(p):return loads(Path(p).read_text())
def digest(raw):return hashlib.sha256(raw).hexdigest()
def plan_hash(plan):return digest((json.dumps(plan,indent=2)+'\n').encode())
def identity(plan,t,i):return plan['run_id']+'/'+t+'/'+str(i)
def checksum(plan,t,i):return digest((digest((plan_hash(plan)+'|'+identity(plan,t,i)).encode())*16).encode())
def check_plan(p):
    assert p['schema']=='r307-driver-plan/v1' and re.fullmatch(r'r3-payload-[A-Za-z0-9_-]{1,25}',p['run_id'])
    assert (uint(p['record_bytes']),uint(p['seed_count']),uint(p['probe_count']),uint(p['max_value_bytes']))==(1024,16,1,34816)
    assert (uint(p['worker_seconds']),uint(p['recovery_seconds']),uint(p['stable_seconds']),uint(p['srs_seconds']))==(120,900,60,10800)
    assert p['deletion_enabled'] is False and p['external_notifications_enabled'] is False
    for t in ['a','b']:uint(p['baselines'][t]);uint(p['baselines'][t]+17)

def audit_phase(directory,phase,p):
    check_plan(p);assert phase in ['seed','recover'];D=Path(directory);results=read(D/'results.json');assert len(results)==2 and {r['tenant']for r in results}=={'a','b'}
    out={}
    for r in results:
        t=r['tenant'];base=p['baselines'][t];run=p['run_id']+'-'+phase+'-'+t;topic='kaas-sbx-'+t+'-events'
        assert r['schema']=='r307-phase-result/v1' and r['run_id']==run and r['phase']==phase and r['status']=='PHASE_COMPLETE_REQUIRES_AUDIT' and r['stage']=='complete' and r['close_complete'] is True
        assert uint(r['elapsed_ms'])<110000
        assert tuple(uint(r[k])for k in ['acks','received','committed'])==((16,0,0)if phase=='seed'else(1,17,17))
        initial=r['initial_snapshot'];assert initial['ok'] is True and initial['membership_observed'] is True
        assert uint(initial['members'])==0 and uint(initial['committed_offset'])==base and uint(initial['log_end_offset'])==base+(0 if phase=='seed'else 16) and uint(initial['log_start_offset'])<=base
        events=journal.read_journal(D/(t+'.jsonl'),run,plan_hash(p),r['journal_seal']);states={};last=-1;receipts=[]
        for e in events:
            kind=e['type'];fields={'id','type','elapsed_ms','topic','durable'}|({'value_bytes','checksum'}if kind=='intent'else{'partition','offset','value_bytes','checksum'}if kind=='receipt'else{'partition','offset'})
            assert set(e)==fields and e['durable'] is True and e['topic']==topic
            n=uint(e['elapsed_ms']);assert last<=n<110000;last=n
            prefix=run+'/'+p['run_id']+'/'+t+'/';assert e['id'].startswith(prefix);suffix=e['id'][len(prefix):];assert re.fullmatch(r'0|[1-9][0-9]*',suffix);i=int(suffix);assert 0<=i<17
            state=states.setdefault(i,{});assert kind in ['intent','ack','receipt','commit'] and kind not in state
            if kind in ['intent','receipt']:assert uint(e['value_bytes'])==1024 and e['checksum']==checksum(p,t,i)
            if kind!='intent':assert uint(e['partition'])==0 and uint(e['offset'])==base+i+(1 if kind=='commit'else 0)
            if kind=='ack':assert'intent'in state
            if kind=='receipt':assert i==len(receipts);receipts.append(i)
            if kind=='commit':assert'receipt'in state
            state[kind]=e
        expected={i:({'intent','ack'}if phase=='seed'else({'intent','ack','receipt','commit'}if i==16 else{'receipt','commit'}))for i in range(16 if phase=='seed'else 17)}
        assert {i:set(v)for i,v in states.items()}==expected
        out[t]={'ack_offsets':[base+i for i in (range(16)if phase=='seed'else[16])],'ack_records':16 if phase=='seed'else 1,'received_records':len(receipts),'journal_sha256':r['journal_seal']['sha256']}
    return {'status':'PHASE_EVIDENCE_VALID','phase':phase,'tenants':out,'plan_sha256':plan_hash(p)}
