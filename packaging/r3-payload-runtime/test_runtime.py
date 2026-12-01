import copy,importlib.util,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,mock_open
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def module(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
a=module('audit',HERE/'audit_run.py');launcher=module('launcher',ROOT/'tests/r3-data/launcher.py')
class RuntimeEvidence(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  import subprocess
  cls.temp=tempfile.TemporaryDirectory();cls.f=Path(cls.temp.name)/'fixture'
  subprocess.run(['node',str(ROOT/'tests/r3-data/emit-runtime-fixture.mjs'),str(cls.f)],check=True,capture_output=True)
  cls.runtime=a.read(cls.f/'runtime.json');cls.completion=a.read(cls.f/'completion.json');cls.observed=a.read(cls.f/'observation.json');cls.raw=(cls.f/'completion.json').read_bytes()
  cls.plan=a.expected(cls.runtime['profile'])
  assert cls.plan==a.read(cls.f/'plan.json'),'independent Python/JS generator disagreement'
 @classmethod
 def tearDownClass(cls):cls.temp.cleanup()
 def check(self,r=None,c=None,o=None):
  # The actual 8 MB generator is cross-checked once above; mutations exercise the join.
  with patch.object(a,'expected',return_value=self.plan):return a.audit(r or self.runtime,c or self.completion,self.f/'journal.jsonl',o or self.observed,self.raw)
 def test_complete_synthetic_is_not_live_acceptance(self):
  self.assertEqual(self.check()['live_acceptance'],'NOT_ASSESSED_BY_LOCAL_TOOL')
 def test_rejects_boolean_negative_or_missing_counts(self):
  for key,val in [('received',True),('committed',-1),('acknowledged',7)]:
   c=copy.deepcopy(self.completion);c['driver'][key]=val
   with self.subTest(key=key),self.assertRaises((ValueError,TypeError)):self.check(c=c)
 def test_rejects_custody_image_lifecycle_and_offsets(self):
  cases=[('client_exit_code',1),('client_exit_code',False),('four_old_Jobs_unchanged_suspended',False),('client_Pod_count',2),('container_image_id','sha256:'+'0'*64),('client_finished_UTC','1970-01-01T00:30:00Z')]
  for key,val in cases:
   o=copy.deepcopy(self.observed);o[key]=val
   with self.subTest(key=key),self.assertRaises((ValueError,TypeError)):self.check(o=o)
  for value in [True,-1,44]:
   o=copy.deepcopy(self.observed);o['final']['kaas-sbx-a-events']['committed']=value
   with self.subTest(offset=value),self.assertRaises((ValueError,TypeError)):self.check(o=o)
  o=copy.deepcopy(self.observed);o['completion_receipt']['sha256']='0'*64
  with self.assertRaises(ValueError):self.check(o=o)
 def test_rejects_wrong_plan_and_enabled_notifications(self):
  for key,val in [('expected_plan_sha256','0'*64),('external_notifications_enabled',True),('application_retries',True)]:
   r=copy.deepcopy(self.runtime);r[key]=val
   with self.subTest(key=key),self.assertRaises((ValueError,TypeError)):self.check(r=r)
class BuildContext(unittest.TestCase):
 def test_preserves_definition_when_platform_rewrites_dockerfile(self):
  import contextlib,io
  prepare=module('prepare',HERE/'prepare_context.py')
  with tempfile.TemporaryDirectory()as temp,contextlib.redirect_stdout(io.StringIO()):
   temp=Path(temp);binary=temp/'fake-binary';binary.write_bytes(b'OFFLINE_FIXTURE_NOT_EXECUTABLE')
   prepare.prepare(binary,temp/'out');c=temp/'out/context'
   submitted=(c/'submitted-build-definition.txt').read_bytes()
   self.assertEqual(submitted,(c/'Dockerfile').read_bytes())
   (c/'Dockerfile').write_bytes(submitted+b'\n# platform metadata\n')
   lines=(c/'SHA256SUMS').read_text().splitlines()
   self.assertFalse(any(line.endswith('  Dockerfile')for line in lines))
   for line in lines:
    digest,name=line.split('  ');self.assertEqual(a.sha((c/name).read_bytes()),digest)
class LauncherGuard(unittest.TestCase):
 def test_absent_arm_fails_without_exec(self):
  with patch('builtins.open',side_effect=FileNotFoundError),patch.object(launcher.os,'execve')as execute,self.assertRaises(SystemExit)as e:launcher.main()
  self.assertEqual(e.exception.code,78);execute.assert_not_called()
 def test_false_flags_fail_without_exec(self):
  handles=[mock_open(read_data='true')(),mock_open(read_data=json.dumps({'execution_authorized':False}))()]
  with patch('builtins.open',side_effect=handles),patch.object(launcher.os,'execve')as execute,self.assertRaises(SystemExit):launcher.main()
  execute.assert_not_called()
 def test_valid_guard_executes_only_bounded_launcher(self):
  r={'execution_authorized':True,'deployment_authorized':True,'mode':'ONE_BOUNDED_PAYLOAD_RUN','job_start_unix_ms':1000000}
  handles=[mock_open(read_data='true')(),mock_open(read_data=json.dumps(r))()]
  with patch('builtins.open',side_effect=handles),patch.object(launcher.time,'time',return_value=1010),patch.dict(launcher.os.environ,{},clear=True),patch.object(launcher.os,'execve')as execute:launcher.main()
  args=execute.call_args.args;self.assertEqual(args[0],'/usr/bin/timeout');self.assertIn('285s',args[1]);self.assertIn('--kill-after=5s',args[1])
if __name__=='__main__':unittest.main()
