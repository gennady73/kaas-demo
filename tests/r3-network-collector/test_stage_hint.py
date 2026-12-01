"""New cases for actual abbreviated installed OVN stage-hint join; no sockets/API."""
import importlib.util,unittest
from pathlib import Path
P=Path(__file__).resolve().parents[2]/'packaging/r3-network-boundary-probe/tools/validate_source_pod.py'
spec=importlib.util.spec_from_file_location('stagehint',P);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
A='d51e421e-0341-4e39-8f72-02947843d2e9';B='d51e421e-0000-4000-8000-000000000000'
class StageHint(unittest.TestCase):
 def test_unique_actual_eight_character_hint_and_full_uuid(self):
  self.assertEqual(m.resolve_stage_hint('d51e421e',[A]),A);self.assertEqual(m.resolve_stage_hint(A,[A]),A)
 def test_collision_or_missing_hint_never_joins(self):
  for values in [[A,B],[]]:
   with self.subTest(values=values),self.assertRaises(m.InvalidSource):m.resolve_stage_hint('d51e421e',values)
 def test_short_or_malformed_hint_never_joins(self):
  for value in ['d51e',None,True,'../../bad']:
   with self.subTest(value=value),self.assertRaises(m.InvalidSource):m.resolve_stage_hint(value,[A])
if __name__=='__main__':unittest.main(verbosity=2)
