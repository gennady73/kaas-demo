"""New META/ADMIN orchestration checks. No cluster or broker calls."""
import contextlib,hashlib,importlib.util,io,json,os,subprocess,sys,time,unittest
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode=True
G=Path(__file__).resolve().parents[2];B=G/'packaging/r3-kafka-authz-probe'
spec=importlib.util.spec_from_file_location('new_authz_supervisor',B/'source/run_probe.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
SDK=Path('/tmp/kaas-auth-compile/libs/kafka-clients-4.2.1.redhat-00003.jar').read_bytes()
class FirstSupervisorTests(unittest.TestCase):
 def profile(self,kind='META'):
  p=json.loads((B/f'disabled/profile-{kind.lower()}.disabled.json').read_text());p.update(execution_enabled=True,deployment_enabled=True,source_resource_commit='a'*40,authorization_reference='synthetic-loopback-only',run_id='r3-'+kind.lower()+'-fixture',window_start_epoch=int(time.time())-1,window_end_epoch=int(time.time())+120,backend_pin={'address':'10.0.0.2','pod_uid':'12345678-1234-1234-1234-123456789abc','service_uid':'12345678-1234-1234-1234-123456789abd','observed_epoch':int(time.time())},cluster_ca_sha256=hashlib.sha256(b'synthetic-public-CA').hexdigest());return p
 def run_case(self,p,outcomes=None,modify_event=None):
  raw=(json.dumps(p)+'\n').encode();events=[];reads=[]
  def files(path,maximum):
   reads.append(str(path))
   if path.name=='profile.json':return raw
   if path.name=='kafka-clients-4.2.1.redhat-00003.jar':return SDK
   if path.name=='ca.crt':return b'synthetic-public-CA'
   if path.name=='password':return b'synthetic-'+path.parent.name.encode()+b'-password'
   raise AssertionError('unexpected read')
  def phase(kind,name,role,password,sdk,address,deadline):
   want=('FOREIGN_DESCRIBE_DENIED' if kind=='META' else 'DESCRIBE_CONFIGS_DENIED') if name=='negative' else ('OWN_METADATA_OK' if kind=='META' else 'DESCRIBE_CONFIGS_OK')
   e={'schema':'kaas-r3-authz-phase/v1','case':kind,'phase':name,'outcome':(outcomes or{}).get(name,want),'peer_ip':address,'rpc_start_attempts':5 if kind=='ADMIN' and name=='negative' else 4,'topic_value_bytes':0,'sdk_stderr_bytes_discarded':0}
   if modify_event:modify_event(e)
   events.append({'role':role,'phase':name,'password_matches_role':password==b'synthetic-'+role.encode()+b'-password'});return e
  with patch.object(m,'file_bytes',side_effect=files),patch.object(m,'source_lock',return_value='b'*64),patch.object(m,'child_phase',side_effect=phase)as child,patch.object(m,'atomic_evidence')as evidence,patch.object(m,'termination_evidence'),patch.dict(m.os.environ,{'R3_AUTHZ_APPROVED_PROFILE_SHA256':hashlib.sha256(raw).hexdigest()},clear=True),contextlib.redirect_stdout(io.StringIO())as stdout:
   code=m.main();result=json.loads(stdout.getvalue());self.assertEqual(result,json.loads(evidence.call_args.args[1]));return code,result,events,reads
 def test_01_META_complete_sandwich(self):
  code,r,events,_=self.run_case(self.profile());self.assertEqual(code,0);self.assertEqual(r['status'],'AUTHORIZATION_BOUNDARY_OBSERVED');self.assertEqual(len(events),3)
 def test_02_foreign_success_stops_before_after_control(self):
  code,r,events,_=self.run_case(self.profile(),{'negative':'FOREIGN_DESCRIBE_ALLOWED'});self.assertEqual(code,100);self.assertEqual(r['status'],'FAIL');self.assertEqual(len(events),2)
 def test_03_wrong_layer_is_inconclusive(self):
  code,r,events,_=self.run_case(self.profile(),{'negative':'METADATA_MISMATCH'});self.assertEqual(r['status'],'INCONCLUSIVE');self.assertEqual(len(events),2)
 def test_04_RPC_drift_cannot_pass(self):
  _,r,_,_=self.run_case(self.profile(),modify_event=lambda e:e.update(rpc_start_attempts=5));self.assertEqual(r['reason'],'PEER_OR_RPC_MISMATCH')
 def test_05_peer_drift_cannot_pass(self):
  _,r,_,_=self.run_case(self.profile(),modify_event=lambda e:e.update(peer_ip='10.0.0.3'));self.assertEqual(r['reason'],'PEER_OR_RPC_MISMATCH')
 def test_06_ADMIN_no_observer_no_credentials_read(self):
  _,r,events,reads=self.run_case(self.profile('ADMIN'));self.assertEqual(r['reason'],'OBSERVER_NOT_READY');self.assertFalse(events);self.assertFalse(any(x.endswith('/password')for x in reads))
 def test_07_ADMIN_selects_one_identity_per_phase(self):
  p=self.profile('ADMIN');p['observer_provisioned_and_approved']=True;code,r,events,reads=self.run_case(p);self.assertEqual(code,0);self.assertEqual([x['role']for x in events],['observer','tenant','observer']);self.assertTrue(all(x['password_matches_role']for x in events))
 def test_08_disabled_gate_does_not_touch_credentials(self):
  p=self.profile();p['execution_enabled']=False;_,r,events,reads=self.run_case(p);self.assertEqual(r['reason'],'DISABLED');self.assertFalse(events);self.assertEqual(reads,['/probe/profile.json'])
 def test_09_stale_binding_stops(self):
  p=self.profile();p['backend_pin']['observed_epoch']-=301;_,r,events,_=self.run_case(p);self.assertEqual(r['reason'],'PIN_AGE');self.assertFalse(events)
 def test_10_boolean_window_refused(self):
  p=self.profile();p['window_start_epoch']=True;_,r,events,_=self.run_case(p);self.assertEqual(r['reason'],'WINDOW');self.assertFalse(events)
 def test_11_child_uses_stdin_and_discards_stderr(self):
  original=m.subprocess.Popen;secret=b'synthetic-private-canary';event={'schema':'kaas-r3-authz-phase/v1','case':'META','phase':'negative','outcome':'FOREIGN_DESCRIBE_DENIED','peer_ip':'10.0.0.2','rpc_start_attempts':4,'topic_value_bytes':0}
  program='import sys;data=sys.stdin.buffer.read();print('+repr(json.dumps(event))+');print("synthetic-private-canary",file=sys.stderr);sys.exit(20)'
  def spawn(command,**kwargs):
   self.assertNotIn(secret.decode(),' '.join(command));self.assertNotIn(secret.decode(),json.dumps(kwargs['env']));return original([sys.executable,'-c',program],**kwargs)
  with patch.object(m.subprocess,'Popen',side_effect=spawn):result=m.child_phase('META','negative','tenant',secret,'4.2.1.redhat-00003','10.0.0.2',time.monotonic()+90)
  self.assertNotIn(secret.decode(),json.dumps(result));self.assertGreater(result['sdk_stderr_bytes_discarded'],0);self.assertIsNone(m.ACTIVE_PROCESS)
 def test_12_new_integration_child_deadline_is_nonpassing(self):
  original=m.subprocess.Popen;children=[]
  def spawn(command,**kwargs):
   p=original([sys.executable,'-c','import sys,time;sys.stdin.buffer.read();time.sleep(10)'],**kwargs);children.append(p);return p
  with patch.object(m.subprocess,'Popen',side_effect=spawn),self.assertRaises(m.Stop)as caught:m.child_phase('META','negative','tenant',b'synthetic','4.2.1.redhat-00003','10.0.0.2',time.monotonic()+3.3)
  self.assertEqual(str(caught.exception),'PHASE_DEADLINE');self.assertIsNotNone(children[0].poll());self.assertIsNone(m.ACTIVE_PROCESS)
if __name__=='__main__':
 r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FirstSupervisorTests))
 Path(os.environ['R3_AUTHZ_SUPERVISOR_RESULT']).write_text(json.dumps({'status':'PASS' if r.wasSuccessful()else 'FAIL','tests':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'source_sha256':hashlib.sha256((B/'source/run_probe.py').read_bytes()).hexdigest(),'network_requests':0,'existing_tests_rerun':False},indent=2)+'\n')
 raise SystemExit(0 if r.wasSuccessful()else 1)
