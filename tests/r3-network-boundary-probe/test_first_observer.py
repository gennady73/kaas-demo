"""New connection-observer guard tests. Socket operations are stubbed; no network."""
import contextlib,errno,hashlib,importlib.util,io,json,os,sys,tempfile,time,unittest
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode=True
G=Path(__file__).resolve().parents[2];B=G/'packaging/r3-network-boundary-probe'
spec=importlib.util.spec_from_file_location('new_network_observer',B/'source/observe.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class FirstNetworkObserverTests(unittest.TestCase):
 def profile(self,case='NET-H',role='negative'):
  p=json.loads((B/f'disabled/profile-{case.lower()}-{role}.json').read_text());p.update(execution_enabled=True,deployment_enabled=True,run_id='r3-'+case.lower()+'-fixture',source_resource_commit='a'*40,authorization_reference='synthetic-first-case',window_start_epoch=int(time.time())-1,window_end_epoch=int(time.time())+120,target_pin={'address':'10.0.0.2','port':8443 if case=='NET-H'else 9093,'namespace':'kaas-demo'if case=='NET-H'else'kaas-kafka','pod_name':'kaas-r2-evidence-fixture'if case=='NET-H'else'kaas-dev-dual-role-0','pod_uid':'12345678-1234-1234-1234-123456789abc','service_uid':'12345678-1234-1234-1234-123456789abd','observed_epoch':int(time.time())});return p
 def run_case(self,p,error=None,namespace=None):
  raw=(json.dumps(p)+'\n').encode();calls=[]
  class Socket:
   def settimeout(self,v):calls.append(('settimeout',v))
   def connect(self,target):
    calls.append(('connect',target))
    if error:raise error
   def close(self):calls.append(('close',))
  def read(path,limit):
   if path.name=='profile.json':return raw
   return (B/'source'/path.name).read_bytes()
  ns=namespace or('kaas-r3-negative-peer'if p['case']=='R3-02-NET-K'and p['role']=='negative'else'kaas-demo')
  with tempfile.TemporaryDirectory(prefix='kaas-net-first-unit-')as tmp:
   out=Path(tmp);(out/'termination.json').touch()
   with patch.object(m,'OUT',out),patch.object(m,'read',side_effect=read),patch.object(m.socket,'socket',return_value=Socket()),patch.dict(m.os.environ,{'R3_NET_APPROVED_PROFILE_SHA256':hashlib.sha256(raw).hexdigest(),'R3_NET_POD_NAMESPACE':ns,'R3_NET_POD_UID':'12345678-1234-1234-1234-123456789abe'},clear=True),contextlib.redirect_stdout(io.StringIO())as stdout:
    code=m.main()
   r=json.loads(stdout.getvalue());self.assertEqual(r,json.loads((out/'result.json').read_text()));self.assertEqual(r,json.loads((out/'termination.json').read_text()));self.assertIsNone(m.SOCKET);return code,r,calls
 def test_01_forbidden_connect_is_failure(self):
  code,r,calls=self.run_case(self.profile());self.assertEqual(code,20);self.assertEqual(r['status'],'FAIL');self.assertEqual(r['reason'],'FORBIDDEN_SOURCE_CONNECTED')
 def test_02_timeout_is_not_security_pass(self):
  code,r,calls=self.run_case(self.profile(),m.socket.timeout());self.assertEqual(code,0);self.assertEqual(r['status'],'OBSERVATION_COMPLETE_NOT_QUALIFICATION');self.assertEqual(r['qualification'],'NOT_ESTABLISHED');self.assertEqual(r['transport_outcome'],'TIMEOUT')
 def test_03_refused_is_not_security_pass(self):
  _,r,_=self.run_case(self.profile(),OSError(errno.ECONNREFUSED,'synthetic-private-error'));self.assertEqual(r['transport_outcome'],'REFUSED');self.assertNotIn('private',json.dumps(r));self.assertEqual(r['qualification'],'NOT_ESTABLISHED')
 def test_04_permitted_connection_observation(self):
  code,r,calls=self.run_case(self.profile(role='positive_before'));self.assertEqual(code,0);self.assertEqual(r['transport_outcome'],'CONNECTED');self.assertEqual(r['connect_start_attempts'],1);self.assertEqual(sum(c[0]=='connect'for c in calls),1)
 def test_05_permitted_failure_is_inconclusive(self):
  _,r,_=self.run_case(self.profile(role='positive_after'),m.socket.timeout());self.assertEqual(r['status'],'INCONCLUSIVE');self.assertEqual(r['reason'],'PERMITTED_CONTROL_FAILED')
 def test_06_local_permission_is_wrong_layer(self):
  _,r,_=self.run_case(self.profile(),OSError(errno.EACCES,'synthetic-private'));self.assertEqual(r['status'],'INCONCLUSIVE');self.assertEqual(r['transport_outcome'],'LOCAL_PERMISSION_DENIED')
 def test_07_egress_route_failure_is_wrong_layer(self):
  _,r,_=self.run_case(self.profile(),OSError(errno.ENETUNREACH,'synthetic'));self.assertEqual(r['status'],'INCONCLUSIVE')
 def test_08_disabled_no_connect(self):
  p=self.profile();p['execution_enabled']=False;_,r,calls=self.run_case(p);self.assertEqual(r['reason'],'DISABLED');self.assertFalse(calls)
 def test_09_wrong_source_namespace_no_connect(self):
  _,r,calls=self.run_case(self.profile('NET-K'),namespace='kaas-demo');self.assertEqual(r['reason'],'SOURCE_IDENTITY');self.assertFalse(calls)
 def test_10_changed_image_no_connect(self):
  p=self.profile();p['runtime_image_reference']='wrong';_,r,calls=self.run_case(p);self.assertEqual(r['reason'],'IMAGE_PIN');self.assertFalse(calls)
 def test_11_stale_target_no_connect(self):
  p=self.profile();p['target_pin']['observed_epoch']-=301;_,r,calls=self.run_case(p);self.assertEqual(r['reason'],'STALE_TARGET');self.assertFalse(calls)
 def test_12_wrong_target_port_no_connect(self):
  p=self.profile();p['target_pin']['port']=9093;_,r,calls=self.run_case(p);self.assertEqual(r['reason'],'TARGET_SCOPE');self.assertFalse(calls)
 def test_13_public_address_no_connect(self):
  p=self.profile();p['target_pin']['address']='8.8.8.8';_,r,calls=self.run_case(p);self.assertEqual(r['reason'],'ADDRESS');self.assertFalse(calls)
 def test_14_no_app_bytes_and_socket_closed(self):
  _,r,calls=self.run_case(self.profile(),m.socket.timeout());self.assertEqual([r[k]for k in ['application_write_calls','Kafka_requests','HTTP_requests','topic_value_bytes','credential_mounts']],[0]*5);self.assertEqual(calls[-1],('close',))
 def test_15_json_nonfinite_and_duplicate_rejected(self):
  for raw in ['{"a":1,"a":2}','{"a":NaN}']:
   with self.subTest(raw=raw),self.assertRaises(m.Stop):m.strict(raw)
if __name__=='__main__':
 r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FirstNetworkObserverTests))
 Path(os.environ['R3_NET_FIRST_RESULT']).write_text(json.dumps({'status':'PASS'if r.wasSuccessful()else'FAIL','tests':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'source_sha256':hashlib.sha256((B/'source/observe.py').read_bytes()).hexdigest(),'network_requests':0,'existing_tests_rerun':False,'live_security_qualification':'NOT_ESTABLISHED'},indent=2)+'\n')
 raise SystemExit(0 if r.wasSuccessful()else 1)
