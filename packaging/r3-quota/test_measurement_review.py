import unittest
from measurement_review import BATCH_HEADER_BYTES,contained_window,review
from test_capsule import CAPSULE
class MeasurementReview(unittest.TestCase):
 def row(self,t,a,key='k',size=1000):return {'invoke_ms':t,'ack_ms':a,'id':key,'value_bytes':size}
 def test_header_arithmetic(self):self.assertEqual(BATCH_HEADER_BYTES,61)
 def test_excludes_straddling_ack_and_half_open_end(self):
  r=contained_window([self.row(0,9999),self.row(1,10000),self.row(2,10001)]);self.assertEqual(r['start_ms'],0);self.assertEqual(r['records'],1)
 def test_value_key_and_header_distinct(self):
  r=contained_window([self.row(0,1,'é')]);self.assertEqual(r['original_value_bytes'],1000);self.assertEqual(r['UTF8_key_bytes'],2);self.assertEqual(r['protocol_lower_bound_bytes'],1063)
 def test_no_skip_or_declared_rate_input(self):self.assertEqual(contained_window([])['protocol_lower_bound_bytes'],0)
 def test_boolean_negative_and_bad_intervals_rejected(self):
  for row in [self.row(True,1),self.row(-1,1),self.row(2,1),self.row(0,1,size=False),self.row(0,1,size=-1)]:
   with self.assertRaises(ValueError):contained_window([row])
 def test_real_capsule_remains_partial(self):
  r=review(CAPSULE);self.assertEqual(r['window']['protocol_lower_bound_bytes'],690584);self.assertEqual(r['window']['records'],619);self.assertTrue(r['protocol_lower_bound_exceeds_nominal_10s_amount']);self.assertFalse(r['original_audit_promoted']);self.assertEqual(r['input_audit_status'],'INCONCLUSIVE_SCOPED_QUOTA_DIAGNOSTIC');self.assertFalse(r['positive_throttle_is_byte_quota_proof'])
if __name__=='__main__':unittest.main()
