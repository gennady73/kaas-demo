import unittest
from audit import p95,max10,identify,expected_checksum
class AuditPrimitives(unittest.TestCase):
 def test_nearest_rank_and_nonfinite(self):
  self.assertEqual(p95(list(range(1,101))),95)
  for a in [[],[float('nan')],[-1],[True]]:
   with self.assertRaises(ValueError):p95(a)
 def test_offer_window_is_measured_not_declared(self):
  self.assertEqual(max10([0,9999,10000]),2000);self.assertEqual(max10([]),0)
 def test_strict_record_bounds(self):
  p={'run_id':'r3-payload-local','topic_A':'kaas-sbx-a-events','topic_B':'kaas-sbx-b-events'}
  self.assertEqual(identify('r3-payload-local-A1/kaas-sbx-a-events/1499/65000',p)[2],1499)
  for suffix in ['1500/65000','0/240000','00/65000']:
   with self.assertRaises(ValueError):identify('r3-payload-local-A1/kaas-sbx-a-events/'+suffix,p)
 def test_checksum_binds_the_full_ID_and_plan(self):
  h=expected_checksum('id','a'*64);self.assertEqual(len(h),64);self.assertNotEqual(h,expected_checksum('other','a'*64));self.assertNotEqual(h,expected_checksum('id','b'*64))
if __name__=='__main__':unittest.main()
