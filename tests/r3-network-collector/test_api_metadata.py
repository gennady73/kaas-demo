"""New regressions for observed collector failures; pure fixtures, no network/cluster."""
import copy,importlib.util,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[2]/'packaging/r3-network-boundary-probe/tools/validate_source_pod.py'
spec=importlib.util.spec_from_file_location('metadata_guards',P);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
U='12345678-1234-1234-1234-123456789abc'
class CollectorMetadata(unittest.TestCase):
 def setUp(self):
  self.pod={'metadata':{'uid':U,'namespace':'kaas-demo','labels':{'probe':'negative'},'ownerReferences':[{'kind':'Job','uid':U}]},'spec':{'nodeName':'worker','automountServiceAccountToken':False,'volumes':[{'name':'source','configMap':{'name':'immutable'}}]}}
 def validate(self,p=None):return m.validate_source_pod(p or self.pod,namespace='kaas-demo',node='worker',labels={'probe':'negative'},job_uid=U)
 def test_omitted_false_api_fields_preserve_safe_source(self):self.assertEqual(self.validate(),U)
 def test_explicit_false_api_fields_preserve_safe_source(self):
  self.pod['spec'].update(hostNetwork=False,hostPID=False,hostIPC=False);self.assertEqual(self.validate(),U)
 def test_host_capabilities_true_are_still_rejected(self):
  for field in ['hostNetwork','hostPID','hostIPC']:
   p=copy.deepcopy(self.pod);p['spec'][field]=True
   with self.subTest(field=field),self.assertRaises(m.InvalidSource):self.validate(p)
 def test_missing_true_or_integer_token_flag_is_not_safe_false(self):
  for value in [None,True,0]:
   p=copy.deepcopy(self.pod)
   if value is None:p['spec'].pop('automountServiceAccountToken')
   else:p['spec']['automountServiceAccountToken']=value
   with self.subTest(value=value),self.assertRaises(m.InvalidSource):self.validate(p)
 def test_wrong_owner_namespace_or_label_rejected(self):
  for kind in ['owner','namespace','label']:
   p=copy.deepcopy(self.pod)
   if kind=='owner':p['metadata']['ownerReferences']=[]
   elif kind=='namespace':p['metadata']['namespace']='other'
   else:p['metadata']['labels']={'probe':'permitted'}
   with self.subTest(kind=kind),self.assertRaises(m.InvalidSource):self.validate(p)
 def test_actual_ovsdb_uuid_singleton_and_sets(self):
  self.assertEqual(m.ovsdb_uuids(['uuid',U]),[U]);self.assertEqual(m.ovsdb_uuids(['set',[]]),[]);self.assertEqual(m.ovsdb_uuids(['set',[['uuid',U]]]),[U])
 def test_malformed_ovsdb_values_rejected(self):
  for value in [None,'uuid',['uuid','spoof'],['set',['uuid',U]],['named-uuid',U]]:
   with self.subTest(value=value),self.assertRaises(m.InvalidSource):m.ovsdb_uuids(value)
if __name__=='__main__':unittest.main(verbosity=2)
