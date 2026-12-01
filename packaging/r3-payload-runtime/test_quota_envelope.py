import unittest
from quota_envelope import assess
class FetchQuotaEnvelope(unittest.TestCase):
 def test_old_64k_cannot_admit_2m(self):
  r=assess(65536,11,1);self.assertEqual(r['maximum_quota_window_bytes'],655360);self.assertFalse(r['response_fits_quota_window'])
 def test_proposed_256k_has_response_headroom(self):
  r=assess(262144,11,1);self.assertEqual(r['maximum_quota_window_bytes'],2621440);self.assertTrue(r['response_fits_quota_window']);self.assertFalse(r['capacity_alone_is_live_proof'])
 def test_reject_boolean_negative_and_degenerate_windows(self):
  for args in [(True,11,1),(65536,True,1),(-1,11,1),(65536,1,1),(65536,11,0)]:
   with self.subTest(args=args),self.assertRaises(ValueError):assess(*args)
 def test_strict_margin_boundary(self):
  r=assess(2162688,2,1);self.assertFalse(r['response_fits_quota_window']);self.assertEqual(r['minimum_integer_rate_with_allowance'],2162689)
if __name__=='__main__':unittest.main()
