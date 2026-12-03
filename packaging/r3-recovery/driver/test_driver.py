import copy,hashlib,json,subprocess,sys,tempfile,unittest,time
from pathlib import Path
from audit import audit_phase,checksum,identity,plan_hash
from coordinator import Coordinator
from adapter import OCAdapter,render
HERE=Path(__file__).parent

def pfixture():
    p=json.loads((HERE/'profile.disabled.json').read_text());p['plan']['baselines']={'a':10,'b':29};return p

def phase_fixture(out,phase,p,alter=None):
    out=Path(out);out.mkdir();results=[]
    for t in ['a','b']:
        run=p['run_id']+'-'+phase+'-'+t;base=p['baselines'][t];topic='kaas-sbx-'+t+'-events';events=[]
        def event(i,kind):
            e={'id':run+'/'+identity(p,t,i),'type':kind,'elapsed_ms':len(events)+1,'topic':topic,'durable':True}
            if kind in ['intent','receipt']:e.update(value_bytes=1024,checksum=checksum(p,t,i))
            if kind!='intent':e.update(partition=0,offset=base+i+(1 if kind=='commit'else 0))
            events.append(e)
        for i in (range(16)if phase=='seed'else[16]):event(i,'intent');event(i,'ack')
        if phase=='recover':
            for i in range(17):event(i,'receipt');event(i,'commit')
        if alter and t=='a':alter(events)
        previous='0'*64;raw=b''
        for n,e in enumerate(events):
            body=json.dumps(e);h=hashlib.sha256(body.encode()).hexdigest();line=(json.dumps({'sequence':n,'run_id':run,'plan_sha256':plan_hash(p),'previous_sha256':previous,'event_json':body,'event_sha256':h})+'\n').encode();raw+=line;previous=hashlib.sha256(line).hexdigest()
        (out/(t+'.jsonl')).write_bytes(raw)
        results.append({'schema':'r307-phase-result/v1','tenant':t,'phase':phase,'run_id':run,'status':'PHASE_COMPLETE_REQUIRES_AUDIT','stage':'complete','acks':16 if phase=='seed'else 1,'received':0 if phase=='seed'else 17,'committed':0 if phase=='seed'else 17,'elapsed_ms':100,'close_complete':True,'initial_snapshot':{'ok':True,'membership_observed':True,'members':0,'committed_offset':base,'log_end_offset':base+(0 if phase=='seed'else 16),'log_start_offset':base},'journal_seal':{'events':len(events),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}})
    (out/'results.json').write_text(json.dumps(results));return out

class Clock:
    def __init__(self):self.t=100
    def now(self):return self.t
    def sleep(self,n):self.t+=n

class Port:
    def __init__(self,out,clock,mode='ok'):
        self.out=out;self.clock=clock;self.mode=mode;self.signals=0;self.faulted=False;self.inventories=0;self.workers=[];self.held=False
    def save(self,n,o):p=self.out/(n+'.json');p.write_text(json.dumps(o));return p.name
    def inventory(self):
        self.inventories+=1;brokers={}
        for i in range(3):
            n='kaas-dev-dual-role-'+str(i);delta=1 if self.faulted and i==1 else 0
            brokers[n]={'uid':'pod'+str(i),'node':'node'+str(i),'node_uid':'nodeuid'+str(i),'image':'image','image_id':'digest','container_ready':True,'container_id':'container'+str(i)+'-'+str(delta),'restarts':delta,'pvc_uid':'pvc'+str(i),'pv_uid':'pv'+str(i),'volume_hash':'hash'+str(i)}
        ready=not(self.mode=='never_recovers'and self.faulted)
        if self.mode=='extra_restart'and self.faulted:brokers['kaas-dev-dual-role-2']['restarts']=1
        if self.mode=='changed_volume'and self.faulted:brokers['kaas-dev-dual-role-1']['pv_uid']='changed'
        if self.mode=='preseed_bad':ready=False
        if self.mode=='stability_failure'and'recover'in self.workers:ready=False
        jobs={'original':{'uid':'job1','suspend':True,'active':0}}
        if self.mode=='job_drift'and self.inventories>1:jobs['original']['uid']='changed'
        return {'ready':ready,'active_jobs':0,'brokers':brokers,'jobs':jobs,'configuration':{'same':True}}
    def metadata(self,p,tag):
        return {'kaas-sbx-'+t+'-events':{'members':0,'committed':base+(17 if tag=='after'else 0),'log_end':base+(17 if tag=='after'else 0),'log_start':base}for t,base in [('a',10),('b',29)]}
    def worker(self,p,phase):
        self.workers.append(phase);self.clock.sleep(10)
        if self.mode=='export_failure'and phase=='seed':raise ValueError('export unavailable')
        alter=(lambda events:events[0].update(checksum='0'*64))if self.mode=='bad_seed'and phase=='seed'else None
        return phase_fixture(self.out/phase,phase,p,alter)
    def bind_process(self):return {'pod_uid':'pod1','captured_monotonic':self.clock.now()}
    def signal(self,b):
        self.signals+=1;self.faulted=True
        if self.mode=='signal_timeout':raise TimeoutError()
        return {'outcome':'UNCERTAIN_NEVER_RETRY'if self.mode=='signal_uncertain'else'ACCEPTED'}
    def hold_terminal(self):
        if self.mode=='hold_failure':raise ValueError('hold')
        self.held=True

class DriverTests(unittest.TestCase):
    def setUp(self):self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.out=Path(self.temp.name);self.clock=Clock()
    def run_case(self,mode='ok',approval=None):
        self.port=Port(self.out,self.clock,mode);self.c=Coordinator(self.port,self.out,self.clock.now,self.clock.sleep)
        return self.c.run(pfixture(),approval if approval is not None else {'live_execution':True,'one_controlled_fault':True,'authority_reference':'synthetic-offline','target_pod_uid':'pod1','not_before_unix':time.time()-1,'not_after_unix':time.time()+1100})
    def test_full_sequence_synthetic_no_cluster(self):
        r=self.run_case();self.assertEqual(r['status'],'PASS_RST01_CONTROLLED_FOLLOWER_ONLY');self.assertEqual(self.port.signals,1);self.assertEqual(r['records_reconciled'],34);self.assertTrue(self.port.held);self.assertEqual(r['t1_monotonic']-r['t0_monotonic'],r['recovery_seconds'])
        names=[x['event']for x in self.c.events];self.assertLess(names.index('SEED_EXPORTED_AND_AUDITED'),names.index('FAULT_INTENT_NO_RETRY'));self.assertLess(names.index('RECOVERED_HEALTH'),names.index('POST_EXPORTED_AND_AUDITED'))
    def test_reuse_or_crash_receipt_cannot_reinject(self):
        self.run_case()
        with self.assertRaises(ValueError):self.c.run(pfixture(),{})
        c=Coordinator(self.port,self.out,self.clock.now,self.clock.sleep)
        with self.assertRaises(ValueError):c.run(pfixture(),{})
        self.assertEqual(self.port.signals,1)
    def test_unapproved_cannot_send_or_fault(self):
        r=self.run_case(approval={});self.assertEqual(self.port.workers,[]);self.assertEqual(self.port.signals,0);self.assertNotIn('PASS',r['status'])
    def test_expired_window_blocks_everything(self):
        approval={'live_execution':True,'one_controlled_fault':True,'authority_reference':'expired','target_pod_uid':'pod1','not_before_unix':time.time()-60,'not_after_unix':time.time()-1}
        r=self.run_case(approval=approval);self.assertNotIn('PASS',r['status']);self.assertEqual(self.port.workers,[]);self.assertEqual(self.port.signals,0)
    def test_bad_initial_health_blocks_data(self):self.assertNotIn('PASS',self.run_case('preseed_bad')['status']);self.assertEqual(self.port.workers,[])
    def test_export_failure_blocks_fault(self):self.run_case('export_failure');self.assertEqual(self.port.signals,0)
    def test_resealed_bad_journal_blocks_fault(self):self.run_case('bad_seed');self.assertEqual(self.port.signals,0)
    def test_old_job_drift_blocks_fault(self):self.run_case('job_drift');self.assertEqual(self.port.signals,0)
    def test_signal_timeout_never_retries(self):r=self.run_case('signal_timeout');self.assertEqual(self.port.signals,1);self.assertNotIn('PASS',r['status'])
    def test_uncertain_signal_observed_recovery_no_second_fault(self):r=self.run_case('signal_uncertain');self.assertEqual(self.port.signals,1);self.assertEqual(r['status'],'INCONCLUSIVE_FAULT_RECEIPT')
    def test_extra_restart_stops(self):self.assertNotIn('PASS',self.run_case('extra_restart')['status']);self.assertEqual(self.port.signals,1)
    def test_PV_identity_change_stops(self):self.assertNotIn('PASS',self.run_case('changed_volume')['status'])
    def test_900s_bound_is_incomplete_not_fake_3h_fail(self):r=self.run_case('never_recovers');self.assertNotIn('PASS',r['status']);self.assertIn('observation bound',r['reason']);self.assertEqual(self.port.signals,1)
    def test_stability_failure_is_incomplete(self):self.assertNotIn('PASS',self.run_case('stability_failure')['status'])
    def test_hold_failure_overrides_success(self):self.assertEqual(self.run_case('hold_failure')['status'],'INCOMPLETE_CONTAINMENT_REVIEW_REQUIRED')
    def test_bad_boolean_offset_rejected_even_when_resealed(self):
        p=pfixture()['plan'];d=phase_fixture(self.out/'seed','seed',p,lambda events:events[1].update(offset=True))
        with self.assertRaises(ValueError):audit_phase(d,'seed',p)
    def test_missing_receipt_rejected_even_when_resealed(self):
        p=pfixture()['plan'];d=phase_fixture(self.out/'recover','recover',p,lambda events:events.pop(3))
        with self.assertRaises(AssertionError):audit_phase(d,'recover',p)
    def test_disabled_adapter_never_invokes_subprocess(self):
        def forbidden(*a,**k):self.fail('subprocess called')
        a=OCAdapter(self.out,pfixture(),runner=forbidden)
        with self.assertRaises(ValueError):a.inventory()
    def test_rendered_all_phases_disabled_no_fault_in_workers(self):
        for phase in ['inspect','seed','recover']:
            cm,j=render(pfixture()['plan'],phase,phase);self.assertTrue(j['spec']['suspend']);self.assertFalse(json.loads(cm['data']['runtime.json'])['execution_enabled']);self.assertEqual(j['spec']['backoffLimit'],0);self.assertEqual(j['spec']['activeDeadlineSeconds'],120);self.assertFalse(j['spec']['template']['spec']['automountServiceAccountToken']);self.assertNotIn('kill -TERM',cm['data']['worker.js'])
    def test_cli_run_without_approval_rejected(self):
        p=subprocess.run([sys.executable,str(HERE/'main.py'),'--run','--out',str(self.out/'must-not-exist')],capture_output=True,text=True);self.assertNotEqual(p.returncode,0);self.assertFalse((self.out/'must-not-exist').exists())
    def test_wrong_implementation_approval_rejected(self):
        from main import verify_lock
        with self.assertRaises(ValueError):verify_lock({'implementation_sha256':'0'*64})
    def test_optimized_python_rejected(self):
        p=subprocess.run([sys.executable,'-O','-c','import audit'],cwd=HERE,capture_output=True);self.assertNotEqual(p.returncode,0)
    def test_oc_metadata_builder_arms_ephemeral_objects_with_mock_runner(self):
        from types import SimpleNamespace
        import yaml
        observed={}
        def runner(command,**kw):
            a=command[2:];verb=a[0];out={}
            if verb=='get'and'--ignore-not-found'in a:return SimpleNamespace(returncode=0,stdout=b'')
            if verb=='create':
                cm,j=list(yaml.safe_load_all(kw['input']));observed.update(cm=cm,job=j)
                self.assertTrue(json.loads(cm['data']['runtime.json'])['execution_enabled']);self.assertFalse(j['spec']['suspend']);return SimpleNamespace(returncode=0,stdout=b'created')
            if verb=='get'and a[1]=='configmap':
                out=copy.deepcopy(observed['cm']);out['metadata']['uid']='cm-uid'
            elif verb=='get'and a[1]=='job':
                out=copy.deepcopy(observed['job']);out['metadata'].update(uid='new-job',resourceVersion='1');out['status']={'succeeded':1,'conditions':[{'type':'Complete','status':'True'}]}
            elif verb=='get'and a[1]=='pods':out={'items':[{'metadata':{'labels':{'job-name':observed['job']['metadata']['name']}},'status':{'containerStatuses':[{'state':{'terminated':{'exitCode':0}},'imageID':observed['job']['spec']['template']['spec']['containers'][0]['image']}]}}]}
            elif verb=='logs':
                message='R307_OFFSETS '+json.dumps({'sample':'metadata-only'});return SimpleNamespace(returncode=0,stdout=('msg='+json.dumps(message)+' source=console\n').encode())
            elif verb=='patch':out=copy.deepcopy(observed['job']);out['spec']['suspend']=True;observed['held']=True
            else:self.fail('unexpected command '+str(a))
            return SimpleNamespace(returncode=0,stdout=json.dumps(out).encode())
        port=OCAdapter(self.out,pfixture(),enabled=True,runner=runner);port.expected_lock=hashlib.sha256((HERE/'implementation-lock.json').read_bytes()).hexdigest();data=port.metadata(pfixture()['plan'],'before');self.assertEqual(data,{'sample':'metadata-only'});self.assertTrue(observed['held'])
    def test_invalid_signal_binding_never_invokes_oc(self):
        port=OCAdapter(self.out,pfixture(),enabled=True,runner=lambda *a,**k:self.fail('oc called'))
        with self.assertRaises(ValueError):port.signal({'process':['-1','2','a'*64,'4']})
if __name__=='__main__':unittest.main()
