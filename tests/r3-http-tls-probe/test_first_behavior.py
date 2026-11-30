"""New HTTP candidate tests; loopback only, no cluster or Kafka API.
Does not import/run any previously completed Kafka AUTH/TLS test suite.
"""
import datetime,hashlib,http.server,importlib.util,json,os,ssl,sys,tempfile,threading,time,unittest
from pathlib import Path
from unittest.mock import patch
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID,ExtendedKeyUsageOID
sys.dont_write_bytecode=True
G=Path(__file__).resolve().parents[2];B=G/'packaging/r3-http-tls-probe'
spec=importlib.util.spec_from_file_location('new_http_candidate',B/'source/supervise.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
BINARY=Path(os.environ.get('R3_HTTP_OFFLINE_K6','/tmp/kaas-r2-live03-offline-20261126/k6'))
OBSERVATIONS=[]
class NewHTTPBehavior(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  if hashlib.sha256(BINARY.read_bytes()).hexdigest()!=m.BINARY:raise RuntimeError('offline binary mismatch')
  cls.tmp=tempfile.TemporaryDirectory(prefix='kaas-http-first-behavior-');cls.root=Path(cls.tmp.name);(cls.root/'empty').mkdir()
  now=datetime.datetime.now(datetime.timezone.utc)
  def ca(label):
   key=ec.generate_private_key(ec.SECP256R1());name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,label)])
   cert=x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(days=1)).not_valid_after(now+datetime.timedelta(days=7)).add_extension(x509.BasicConstraints(ca=True,path_length=0),True).sign(key,hashes.SHA256())
   return key,cert
  key,cert=ca('synthetic-good-root');_,wrong=ca('synthetic-unrelated-root');serverkey=ec.generate_private_key(ec.SECP256R1())
  leaf=x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'synthetic-server')])).issuer_name(cert.subject).public_key(serverkey.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(days=1)).not_valid_after(now+datetime.timedelta(days=1)).add_extension(x509.BasicConstraints(ca=False,path_length=None),True).add_extension(x509.SubjectAlternativeName([x509.DNSName('kaas-r2-evidence.kaas-demo.svc')]),False).add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),False).sign(key,hashes.SHA256())
  for name,value in [('good.pem',cert),('wrong.pem',wrong),('leaf.pem',leaf)]: (cls.root/name).write_bytes(value.public_bytes(serialization.Encoding.PEM))
  (cls.root/'leaf.key').write_bytes(serverkey.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()));os.chmod(cls.root/'leaf.key',0o600)
  cls.requests=[]
  class Handler(http.server.BaseHTTPRequestHandler):
   def do_GET(self):
    cls.requests.append({'path':self.path,'authorization_present':self.headers.get('Authorization')is not None})
    self.send_response(404);self.send_header('Content-Length','0');self.end_headers()
   def log_message(self,*a):pass
  cls.server=http.server.HTTPServer(('127.0.0.1',0),Handler)
  ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.minimum_version=ssl.TLSVersion.TLSv1_2;ctx.load_cert_chain(cls.root/'leaf.pem',cls.root/'leaf.key');cls.server.socket=ctx.wrap_socket(cls.server.socket,server_side=True)
  cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
  # Fixture-only transport seam. Production source still rejects loopback and fixed8443.
  source=(B/'source/http_phase.js').read_text();source=source.replace('if(!validIP||',"if(!(validIP||ip==='127.0.0.1')||").replace("+':8443/__kaas_r3_tls_probe__'","+':"+str(cls.server.server_port)+"/__kaas_r3_tls_probe__'")
  cls.fixture=cls.root/'http_phase.js';cls.fixture.write_text(source)
 @classmethod
 def tearDownClass(cls):
  cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=2);cls.tmp.cleanup()
 def loopback(self,kind):
  original=m.subprocess.Popen
  def spawn(command,**kwargs):
   command=list(command);command[0]=str(BINARY);command[-1]=str(self.fixture)
   env=dict(kwargs['env']);env['HOME']=str(self.root);env['SSL_CERT_FILE']=str(self.root/('wrong.pem' if env['SSL_CERT_FILE']=='/probe/wrong-ca.crt' else 'good.pem'));env['SSL_CERT_DIR']=str(self.root/'empty');kwargs['env']=env
   return original(command,**kwargs)
  before=len(self.requests);events=[]
  with patch.object(m.subprocess,'Popen',side_effect=spawn):
   for phase in m.PHASES:events.append(m.phase(kind,phase,'127.0.0.1',time.monotonic()+90))
  self.assertEqual([e['outcome'] for e in events],['HTTP_TLS_OK','X509_UNKNOWN_AUTHORITY' if kind=='HCA' else 'X509_HOSTNAME_MISMATCH','HTTP_TLS_OK'])
  self.assertEqual(len(self.requests)-before,2)
  self.assertTrue(all(x['path']=='/__kaas_r3_tls_probe__' and not x['authorization_present'] for x in self.requests))
  self.assertIsNone(m.ACTIVE);OBSERVATIONS.append({'case':kind,'events':events,'loopback':True,'fixture_transport_only_changes':['allow127.0.0.1 in fixture JS','ephemeral loopback port','fixture trust paths','same pinned cached binary'],'HTTP_requests_received':2,'negative_HTTP_requests_received':0})
 def test_01_hca_first_real_http_stack(self):self.loopback('HCA')
 def test_02_hhost_first_real_http_stack(self):self.loopback('HHOST')
 def test_03_duplicate_json_rejected(self):
  with self.assertRaises(m.Stop):m.decode('{"a":1,"a":2}')
 def test_04_nonfinite_json_rejected(self):
  with self.assertRaises(m.Stop):m.decode('{"a":NaN}')
 def test_05_private_binding_valid_and_bad_inputs_rejected(self):
  p={'address':'10.0.0.2','namespace':'kaas-demo','pod_name':'kaas-r2-evidence-fixture','pod_uid':'12345678-1234-1234-1234-123456789abc','service_name':'kaas-r2-evidence','service_uid':'12345678-1234-1234-1234-123456789abd','observed_epoch':int(time.time())}
  self.assertEqual(m.pin(p)['address'],'10.0.0.2')
  for k,v in [('address','127.0.0.1'),('address','8.8.8.8'),('address','10.000.0.1'),('address','example.invalid'),('observed_epoch',True),('observed_epoch',int(time.time())-301),('pod_uid','spoof'),('namespace','other')]:
   with self.subTest(k=k,v=v),self.assertRaises(m.Stop):m.pin(dict(p,**{k:v}))
 def test_06_disabled_main_does_not_start_child(self):
  with patch.object(m,'read',return_value=b'{"execution_enabled":false,"deployment_enabled":false}'),patch.object(m,'phase')as child,patch.object(m,'emit',return_value=100)as emit:
   self.assertEqual(m.main(),100);child.assert_not_called();self.assertEqual(emit.call_args.args[0]['reason'],'DISABLED')
 def test_07_raw_output_redacted_and_duplicate_safe_record_refused(self):
  # A real resistant-free local child emits two valid-looking safe records: cardinality must fail.
  original=m.subprocess.Popen;event={'schema':'kaas-r3-http-tls-phase/v1','phase':'negative','case':'HCA','outcome':'X509_UNKNOWN_AUTHORITY','http_client_invocations':1,'status':0,'error_code':1310,'peer_ip':'','tls_version':'','Kafka_requests':0,'credential_headers':0}
  raw=json.dumps(event);program='print('+repr(raw)+');print('+repr(raw)+');print("synthetic-private-canary")'
  def spawn(command,**kwargs):return original([sys.executable,'-c',program],**kwargs)
  with patch.object(m.subprocess,'Popen',side_effect=spawn),self.assertRaises(m.Stop)as caught:m.phase('HCA','negative','127.0.0.1',time.monotonic()+90)
  self.assertEqual(str(caught.exception),'PHASE_RESULT_CARDINALITY');self.assertNotIn('canary',str(caught.exception));self.assertIsNone(m.ACTIVE)
if __name__=='__main__':
 output=Path(os.environ['R3_HTTP_FIRST_RESULT'])
 if output.exists():raise SystemExit('Refuse to overwrite an existing test receipt')
 selected=os.environ.get('R3_HTTP_SELECT_FAILED_ONLY')=='true'
 suite=unittest.TestSuite([NewHTTPBehavior('test_01_hca_first_real_http_stack'),NewHTTPBehavior('test_02_hhost_first_real_http_stack')]) if selected else unittest.defaultTestLoader.loadTestsFromTestCase(NewHTTPBehavior)
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 output.write_text(json.dumps({'status':'PASS' if result.wasSuccessful()else 'FAIL','tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'observations':OBSERVATIONS,'runtime_production_source_sha256':{f:hashlib.sha256((B/'source'/f).read_bytes()).hexdigest() for f in ['http_phase.js','supervise.py']},'existing_tests_rerun':(B/'evidence/first-behavior.json').exists(),'selected_failed_HTTP_only':selected,'completed_HTTP_guard_cases_repeated':not selected,'sandbox_requests':0,'Kafka_requests':0},indent=2)+'\n')
 raise SystemExit(0 if result.wasSuccessful()else 1)
