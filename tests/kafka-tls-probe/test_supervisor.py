"""Offline only. Supervisor phases use mocks or local Python child processes.
No Kafka, oc/kubectl, credentials or sandbox connections are used.
"""
import contextlib,copy,hashlib,importlib.util,io,json,os,signal,subprocess,sys,tempfile,time,unittest
from pathlib import Path
from unittest import mock
BASE=Path(__file__).resolve().parents[2]/'packaging/r3-kafka-tls-probe'
CANARY='SYNTHETIC_PROVIDER_TEXT_NOT_A_REAL_CREDENTIAL'
LEAF='a'*64

def module():
 spec=importlib.util.spec_from_file_location('tls_offline_subject',BASE/'source/run_probe.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def event(kind,phase,leaf=LEAF):
 return {'schema':'kaas-r3-tls-phase/v1','phase':phase,'outcome':('PKIX_CHAIN_REJECTED' if kind=='KCA' else 'ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN') if phase=='negative' else 'TLS_OK','leaf_sha256':leaf,'connections':1,'peer_ip':'10.131.0.19','chain_accepted':not(kind=='KCA' and phase=='negative'),'kafka_protocol_requests':0,'stderr_bytes_discarded':0}

def alive(pid):
 try:return Path('/proc/'+str(pid)+'/stat').read_text().split()[2]!='Z'
 except FileNotFoundError:return False

class SupervisorTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='kaas-tls-supervisor-');self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.m=module();self.m.ROOT=self.root/'probe';self.m.ROOT.mkdir();self.m.EVIDENCE=self.root/'evidence';self.m.EVIDENCE.mkdir();(self.m.EVIDENCE/'termination.json').touch()
  self.m.CA=self.root/'real-ca.crt';self.m.CA.write_bytes((BASE/'fixtures/wrong-ca.crt').read_bytes())
  for f in ['TlsBoundaryProbe.java','run_probe.py']:(self.m.ROOT/f).write_bytes((BASE/'source'/f).read_bytes())
  (self.m.ROOT/'wrong-ca.crt').write_bytes((BASE/'fixtures/wrong-ca.crt').read_bytes())
  lock={'files':{f:hashlib.sha256((self.m.ROOT/f).read_bytes()).hexdigest() for f in ['TlsBoundaryProbe.java','run_probe.py','wrong-ca.crt']}}
  (self.m.ROOT/'source-lock.json').write_text(json.dumps(lock))
  self.p=json.loads((BASE/'disabled/profile-kca.disabled.json').read_text());self.p.update(deployment_enabled=True,execution_enabled=True,source_resource_commit='1'*40,authorization_reference='OFFLINE_FIXTURE_ONLY',window_start_epoch=int(time.time())-1,window_end_epoch=int(time.time())+120)
  self.p['backend_pin']['observed_epoch']=int(time.time())
  self.calls=[];self.address_calls=[]
 def write_profile(self,raw=None):
  raw=(json.dumps(self.p)+'\n').encode() if raw is None else raw
  (self.m.ROOT/'profile.json').write_bytes(raw);return hashlib.sha256(raw).hexdigest()
 def run_main(self,handler=None,raw=None,envhash=None):
  digest=self.write_profile(raw)
  def fake(kind,phase,leaf,address,deadline):
   self.address_calls.append(address);self.calls.append(phase);return (handler or event)(kind,phase)
  output=io.StringIO()
  with mock.patch.dict(os.environ,{'R3_TLS_APPROVED_PROFILE_SHA256':envhash or digest}),mock.patch.object(self.m,'child_phase',side_effect=fake),contextlib.redirect_stdout(output):code=self.m.main()
  text=output.getvalue();result=json.loads(text)
  self.assertNotIn(CANARY,text);return code,result,text
 def assert_nonpass(self,code,r):
  self.assertNotEqual(code,0);self.assertNotEqual(r['status'],'TLS_BOUNDARY_OBSERVED')
 def test_kca_pair_and_evidence_channels(self):
  c,r,t=self.run_main();self.assertEqual(c,0);self.assertEqual(len(r['events']),3);self.assertEqual(json.loads((self.m.EVIDENCE/'result.json').read_text()),r);self.assertEqual(json.loads((self.m.EVIDENCE/'termination.json').read_text()),r)
 def test_khost_pair(self):
  self.p['case']='R3-02-KHOST';c,r,t=self.run_main();self.assertEqual(c,0);self.assertEqual(r['events'][1]['outcome'],'ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN')
 def test_negative_success_stops_without_after_control(self):
  def h(k,p):
   e=event(k,p)
   if p=='negative':e['outcome']='TLS_OK'
   return e
  c,r,t=self.run_main(h);self.assertEqual(r['status'],'FAIL');self.assertEqual(self.calls,['positive_before','negative']);self.assertNotEqual(c,0)
 def test_failed_first_positive_stops(self):
  c,r,t=self.run_main(lambda k,p:{**event(k,p),'outcome':'TLS_FAILURE_INCONCLUSIVE'});self.assert_nonpass(c,r);self.assertEqual(len(self.calls),1)
 def test_failed_after_control_nonpassing(self):
  c,r,t=self.run_main(lambda k,p:{**event(k,p),'outcome':'TLS_FAILURE_INCONCLUSIVE'} if p=='positive_after' else event(k,p));self.assert_nonpass(c,r)
 def test_wrong_layer_negative_nonpassing(self):
  c,r,t=self.run_main(lambda k,p:{**event(k,p),'outcome':'ENDPOINT_CHECK_REJECTED_AFTER_VALID_CHAIN'} if p=='negative' else event(k,p));self.assert_nonpass(c,r)
 def test_leaf_change_nonpassing(self):
  c,r,t=self.run_main(lambda k,p:event(k,p,'b'*64) if p=='negative' else event(k,p));self.assert_nonpass(c,r);self.assertEqual(r['reason'],'PEER_CERT_CHANGED')
 def test_wrong_chain_stage_nonpassing(self):
  c,r,t=self.run_main(lambda k,p:{**event(k,p),'chain_accepted':True});self.assert_nonpass(c,r)
 def test_zero_connection_nonpassing(self):
  c,r,t=self.run_main(lambda k,p:{**event(k,p),'connections':0});self.assert_nonpass(c,r)
 def test_missing_leaf_nonpassing(self):
  c,r,t=self.run_main(lambda k,p:event(k,p,'none'));self.assert_nonpass(c,r)
 def test_ca_drift_nonpassing(self):
  def h(k,p):self.m.CA.write_text('changed');return event(k,p)
  c,r,t=self.run_main(h);self.assert_nonpass(c,r);self.assertEqual(r['reason'],'TRUST_CHANGED')
 def test_source_drift_prevents_child(self):
  (self.m.ROOT/'TlsBoundaryProbe.java').write_text('changed');c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_disabled_gate_prevents_child(self):
  self.p['execution_enabled']=False;c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_hash_mismatch_prevents_child(self):
  c,r,t=self.run_main(envhash='0'*64);self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_wrong_scope_prevents_child(self):
  self.p['transport_contract']['port']=1;c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_missing_source_commit_prevents_child(self):
  self.p['source_resource_commit']=None;c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_expired_window_prevents_child(self):
  self.p['window_end_epoch']=int(time.time())-2;c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_boolean_window_prevents_child(self):
  self.p['window_start_epoch']=True;c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_duplicate_profile_key_prevents_child(self):
  raw=json.dumps(self.p).rstrip('}')+',"case":"R3-02-KHOST"}';c,r,t=self.run_main(raw=raw.encode());self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_nan_profile_prevents_child(self):
  raw=json.dumps(self.p).rstrip('}')+',"extra":NaN}';c,r,t=self.run_main(raw=raw.encode());self.assert_nonpass(c,r)
 def test_first_phase_external_stop_is_inconclusive(self):
  def h(k,p):raise self.m.Stop('EXTERNAL_STOP')
  c,r,t=self.run_main(h);self.assert_nonpass(c,r);self.assertEqual(r['status'],'INCONCLUSIVE');self.assertEqual(r['events'],[])
 def test_provider_exception_text_redacted(self):
  def h(k,p):raise RuntimeError(CANARY)
  c,r,t=self.run_main(h);self.assert_nonpass(c,r);self.assertNotIn(CANARY,(self.m.EVIDENCE/'result.json').read_text())
 def test_overall_deadline_no_pass(self):
  with mock.patch.object(self.m.time,'monotonic',side_effect=[0,91,91]):c,r,t=self.run_main()
  self.assert_nonpass(c,r)
 def test_result_write_failure_no_pass(self):
  with mock.patch.object(self.m,'atomic_evidence',side_effect=OSError(CANARY)):c,r,t=self.run_main()
  self.assert_nonpass(c,r);self.assertEqual(c,101)
 def test_termination_write_failure_no_pass(self):
  with mock.patch.object(self.m,'termination_evidence',side_effect=OSError(CANARY)):c,r,t=self.run_main()
  self.assert_nonpass(c,r);self.assertEqual(c,101)
 def test_final_deadline_no_pass_even_if_provisional_file_exists(self):
  with mock.patch.object(self.m.time,'monotonic',side_effect=[0,1,2,95]):c,r,t=self.run_main()
  self.assert_nonpass(c,r);self.assertEqual(c,101)
 def test_atomic_symlink_refused(self):
  target=self.root/'victim';target.write_text('untouched');(self.m.EVIDENCE/'.result.json.partial').symlink_to(target)
  with self.assertRaises(OSError):self.m.atomic_evidence('result.json',b'fixture')
  self.assertEqual(target.read_text(),'untouched')
 def test_termination_symlink_refused(self):
  p=self.m.EVIDENCE/'termination.json';p.unlink();target=self.root/'victim';target.write_text('untouched');p.symlink_to(target)
  with self.assertRaises(OSError):self.m.termination_evidence(b'fixture')
  self.assertEqual(target.read_text(),'untouched')

 def test_all_phases_receive_one_numeric_backend(self):
  c,r,t=self.run_main();self.assertEqual(c,0);self.assertEqual(self.address_calls,['10.131.0.19']*3);self.assertEqual(r['backend_pin']['pod_uid'],self.p['backend_pin']['pod_uid'])
 def test_peer_address_drift_nonpassing(self):
  c,r,t=self.run_main(lambda k,p:{**event(k,p),'peer_ip':'10.131.0.20'});self.assert_nonpass(c,r);self.assertEqual(r['reason'],'PEER_ADDRESS_CHANGED');self.assertEqual(len(self.calls),1)
 def test_missing_backend_prevents_any_phase(self):
  del self.p['backend_pin'];c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_bootstrap_DNS_is_not_a_numeric_backend(self):
  self.p['backend_pin']['address']='kaas-dev-kafka-bootstrap.kaas-kafka.svc';c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_stale_backend_prevents_any_phase(self):
  self.p['backend_pin']['observed_epoch']=int(time.time())-301;c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_boolean_backend_observation_prevents_any_phase(self):
  self.p['backend_pin']['observed_epoch']=True;c,r,t=self.run_main();self.assert_nonpass(c,r);self.assertEqual(self.calls,[])
 def test_backend_becomes_stale_no_fallback(self):
  now=int(time.time());self.p['backend_pin']['observed_epoch']=now
  with mock.patch.object(self.m.time,'time',side_effect=[now,now,now,now+301]):c,r,t=self.run_main()
  self.assert_nonpass(c,r);self.assertEqual(r['reason'],'BACKEND_READINESS_STALE');self.assertEqual(self.calls,['positive_before'])

class BackendSelectionTests(unittest.TestCase):
 def setUp(self):
  self.m=module();self.snapshot=BASE.parents[1]/'qualification/r3/r3-02/kca-run-2026-11-30'
  self.slices=json.loads((self.snapshot/'bootstrap-endpoints.json').read_text());self.brokers=json.loads((self.snapshot/'broker-readiness.json').read_text());self.now=int(time.time())
 def pin(self):return self.m.select_backend(self.slices,self.brokers,self.now)
 def test_deterministic_selection_ignores_list_order(self):
  a=self.pin();self.slices.reverse();self.slices[0]['endpoints'].reverse();self.brokers.reverse();b=self.pin()
  self.assertEqual((a['address'],a['pod_uid']),(b['address'],b['pod_uid']));self.assertEqual(a['pod_name'],'kaas-dev-dual-role-0')
 def test_unready_backend_not_selected(self):
  self.brokers[0]['conditions']=[];self.assertNotEqual(self.pin()['pod_name'],self.brokers[0]['name'])
 def test_terminating_backend_not_selected(self):
  selected=self.pin()['pod_name']
  for ep in self.slices[0]['endpoints']:
   if ep['targetRef']['name']==selected:ep['conditions']['terminating']=True
  self.assertNotEqual(self.pin()['pod_name'],selected)
 def test_wrong_service_rejected(self):
  self.slices[0]['metadata']['labels']['kubernetes.io/service-name']='other'
  with self.assertRaises(self.m.Stop):self.pin()
 def test_wrong_port_rejected(self):
  self.slices[0]['ports']=[{'port':9092,'protocol':'TCP'}]
  with self.assertRaises(self.m.Stop):self.pin()
 def test_spoofed_broker_labels_rejected(self):
  for p in self.brokers:p['labels']['strimzi.io/cluster']='other'
  with self.assertRaises(self.m.Stop):self.pin()
 def test_duplicate_backend_address_rejected(self):
  self.slices[0]['endpoints'][1]['addresses']=self.slices[0]['endpoints'][0]['addresses']
  with self.assertRaises(self.m.Stop):self.pin()
 def test_pod_uid_drift_refused_not_reselected(self):
  pin=self.pin()
  for p in self.brokers:
   if p['name']==pin['pod_name']:p['uid']='00000000-0000-0000-0000-000000000001'
  with self.assertRaises(self.m.Stop):self.m.revalidate_backend_pin(pin,self.slices,self.brokers,self.now)
 def test_address_drift_refused_not_reselected(self):
  pin=self.pin()
  for e in self.slices[0]['endpoints']:
   if e['targetRef']['name']==pin['pod_name']:e['addresses']=['10.131.0.20']
  with self.assertRaises(self.m.Stop):self.m.revalidate_backend_pin(pin,self.slices,self.brokers,self.now)
 def test_unchanged_binding_can_refresh_witness(self):
  pin=self.pin();fresh=self.m.revalidate_backend_pin(pin,self.slices,self.brokers,self.now+1);self.assertEqual(fresh['pod_uid'],pin['pod_uid']);self.assertEqual(fresh['observed_epoch'],self.now+1)
 def test_nonprivate_or_DNS_addresses_rejected(self):
  for value in ['127.0.0.1','8.8.8.8','169.254.1.1','::1','10.01.0.1','kaas-dev-kafka-bootstrap.kaas-kafka.svc',True]:
   with self.subTest(value=value),self.assertRaises(self.m.Stop):self.m.backend_ip(value)

class ChildContainmentTests(unittest.TestCase):
 def setUp(self):self.m=module();self.spawned=[]
 def run_child(self,program,deadline=8):
  real=subprocess.Popen
  def spawn(command,**kwargs):
   self.assertEqual(command[0],'java');self.assertEqual(command[-1],'10.131.0.19');self.assertIn('/probe/TlsBoundaryProbe.java',command);self.assertEqual(kwargs['stdin'],subprocess.DEVNULL);self.assertTrue(kwargs['start_new_session']);self.assertNotIn('JAVA_TOOL_OPTIONS',kwargs['env']);self.assertNotIn('SYNTHETIC_SENSITIVE_ENV',kwargs['env'])
   p=real(['/usr/bin/python3.9','-I','-c',program],**kwargs);self.spawned.append(p);return p
  with mock.patch.dict(os.environ,{'JAVA_TOOL_OPTIONS':CANARY,'SYNTHETIC_SENSITIVE_ENV':CANARY}),mock.patch.object(self.m.subprocess,'Popen',side_effect=spawn):
   return self.m.child_phase('KCA','positive_before','none','10.131.0.19',time.monotonic()+deadline)
 def tearDown(self):
  for p in self.spawned:
   self.assertIsNotNone(p.poll());self.assertFalse(alive(p.pid));self.assertIsNone(self.m.ACTIVE_PROCESS)
 def encoded(self,change=None):
  d=event('KCA','positive_before');d.pop('stderr_bytes_discarded');d.update(change or {});return repr(json.dumps(d))
 def test_child_stderr_redacted_and_environment_scrubbed(self):
  e=self.run_child('import sys;sys.stderr.write('+repr(CANARY)+');print('+self.encoded()+')');self.assertEqual(e['stderr_bytes_discarded'],len(CANARY));self.assertNotIn(CANARY,json.dumps(e))
 def test_child_boolean_connection_rejected(self):
  with self.assertRaises(self.m.Stop):self.run_child('print('+self.encoded({'connections':True})+')')
 def test_child_extra_field_rejected(self):
  with self.assertRaises(self.m.Stop):self.run_child('print('+self.encoded({'extra':CANARY})+')')
 def test_child_kafka_RPC_nonzero_rejected(self):
  with self.assertRaises(self.m.Stop):self.run_child('print('+self.encoded({'kafka_protocol_requests':1})+')')
 def test_child_exit_mismatch_rejected(self):
  with self.assertRaises(self.m.Stop):self.run_child('import sys;print('+self.encoded()+');sys.exit(20)')
 def test_child_wrong_phase_rejected(self):
  with self.assertRaises(self.m.Stop):self.run_child('print('+self.encoded({'phase':'negative'})+')')
 def test_child_unknown_outcome_rejected(self):
  with self.assertRaises(self.m.Stop):self.run_child('print('+self.encoded({'outcome':CANARY})+')')
 def test_stdout_overflow_terminates_child(self):
  with self.assertRaises(self.m.Stop):self.run_child('import sys,time;sys.stdout.write("x"*9000);sys.stdout.flush();time.sleep(30)')
 def test_stderr_overflow_terminates_child(self):
  with self.assertRaises(self.m.Stop):self.run_child('import sys,time;sys.stderr.write("x"*70000);sys.stderr.flush();time.sleep(30)')
 def test_late_success_terminated_nonpassing(self):
  with self.assertRaises(self.m.Stop):self.run_child('import time;time.sleep(10);print('+self.encoded()+')',3.1)
 def test_streams_closed_but_process_live_nonpassing(self):
  with self.assertRaises(self.m.Stop):self.run_child('import os,time;os.close(1);os.close(2);time.sleep(30)',3.1)
 def test_SIGTERM_resistant_process_group_killed(self):
  with self.assertRaises(self.m.Stop):self.run_child('import signal,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);time.sleep(30)',3.1)

 def test_descendant_process_group_terminated(self):
  with tempfile.TemporaryDirectory(prefix='kaas-tls-child-group-') as tmp:
   pidfile=Path(tmp)/'descendant.pid'
   descendant='import os,signal,time;from pathlib import Path;signal.signal(signal.SIGTERM,signal.SIG_IGN);Path('+repr(str(pidfile))+').write_text(str(os.getpid()));time.sleep(30)'
   program='import signal,subprocess,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);subprocess.Popen(["/usr/bin/python3.9","-I","-c",'+repr(descendant)+']);time.sleep(30)'
   try:
    with self.assertRaises(self.m.Stop):self.run_child(program,3.1)
    self.assertTrue(pidfile.exists());pid=int(pidfile.read_text());self.assertFalse(alive(pid))
   finally:
    if pidfile.exists():
     pid=int(pidfile.read_text())
     if alive(pid):os.kill(pid,signal.SIGKILL)

class ExternalSignalTests(unittest.TestCase):
 setUp=SupervisorTests.setUp
 write_profile=SupervisorTests.write_profile
 def test_SIGTERM_during_first_phase_reaps_child_and_records_inconclusive(self):
  digest=self.write_profile();pidfile=self.root/'active-child.pid';driver=self.root/'driver.py'
  child='import os,time;from pathlib import Path;Path('+repr(str(pidfile))+').write_text(str(os.getpid()));time.sleep(30)'
  driver.write_text('import importlib.util,signal,subprocess,sys\nfrom pathlib import Path\n'+
   'spec=importlib.util.spec_from_file_location("subject",'+repr(str(BASE/'source/run_probe.py'))+')\nm=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)\n'+
   'm.ROOT=Path('+repr(str(self.m.ROOT))+');m.EVIDENCE=Path('+repr(str(self.m.EVIDENCE))+');m.CA=Path('+repr(str(self.m.CA))+')\n'+
   'real=subprocess.Popen\ndef spawn(command,**kwargs):\n assert command[0]=="java"\n return real(["/usr/bin/python3.9","-I","-c",'+repr(child)+'],**kwargs)\n'+
   'm.subprocess.Popen=spawn\nsignal.signal(signal.SIGTERM,m.external_stop);signal.signal(signal.SIGINT,m.external_stop)\nraise SystemExit(m.main())\n')
  env=dict(os.environ);env['R3_TLS_APPROVED_PROFILE_SHA256']=digest
  proc=subprocess.Popen(['/usr/bin/python3.9','-I',str(driver)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,start_new_session=True)
  try:
   end=time.monotonic()+5
   while not pidfile.exists() and proc.poll() is None and time.monotonic()<end:time.sleep(.02)
   self.assertTrue(pidfile.exists());pid=int(pidfile.read_text());proc.send_signal(signal.SIGTERM)
   stdout,stderr=proc.communicate(timeout=6);r=json.loads(stdout)
   self.assertNotEqual(proc.returncode,0);self.assertEqual(r['status'],'INCONCLUSIVE');self.assertEqual(r['reason'],'EXTERNAL_STOP');self.assertEqual(r['events'],[])
   self.assertFalse(alive(pid));self.assertNotIn(CANARY,stdout.decode()+stderr.decode())
   self.assertEqual(json.loads((self.m.EVIDENCE/'termination.json').read_text()),r)
  finally:
   if proc.poll() is None:os.killpg(proc.pid,signal.SIGKILL);proc.wait(timeout=3)
   if pidfile.exists() and alive(int(pidfile.read_text())):os.kill(int(pidfile.read_text()),signal.SIGKILL)

if __name__=='__main__':unittest.main(verbosity=2)
