"""Offline regressions against the exported evidence capsule; no live IO."""
import json, shutil, tempfile, unittest
from pathlib import Path
from audit import audit
CAPSULE=Path(__file__).resolve().parents[2]/'qualification/r3/r3-05/run-2026-12-01'
class CapsuleRegression(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.e=Path(self.tmp.name)
  for name in ['plan.json','runtime.json','client.log','final-offsets.json','topology-before.json','topology-after.json','lifecycle-latest.json']:shutil.copyfile(CAPSULE/name,self.e/name)
  for role in ['A1','A2','Bp','Ac','Bc']:(self.e/(role+'.jsonl')).symlink_to(CAPSULE/(role+'.jsonl'))
 def tearDown(self):self.tmp.cleanup()
 def test_reconciled_fairness_does_not_close_unmet_pressure(self):
  r=audit(self.e);self.assertEqual(r['received_and_committed_records'],3983);self.assertTrue(r['B_fairness_criterion_matched']);self.assertEqual(r['status'],'INCONCLUSIVE_SCOPED_QUOTA_DIAGNOSTIC');self.assertFalse(r['producer_and_consumer_pressure_envelopes_reached'])
 def test_nonzero_final_lag_rejected(self):
  p=self.e/'final-offsets.json';d=json.loads(p.read_text());d['kaas-sbx-b-events']['committed']-=1;p.write_text(json.dumps(d))
  with self.assertRaises(AssertionError):audit(self.e)
 def test_missing_delivery_trace_rejected(self):
  p=self.e/'client.log';lines=p.read_text().splitlines();idx=next(i for i,l in enumerate(lines)if 'R305_DELIVERY 'in l);del lines[idx];p.write_text('\n'.join(lines)+'\n')
  with self.assertRaises(AssertionError):audit(self.e)
 def test_positive_throttle_not_invented_from_declared_load(self):
  p=self.e/'client.log';p.write_text('\n'.join(l for l in p.read_text().splitlines()if 'R305_THROTTLE 'not in l)+'\n');r=audit(self.e);self.assertFalse(r['producer_positive_SDK_throttle']);self.assertFalse(r['consumer_positive_SDK_throttle']);self.assertEqual(r['status'],'INCONCLUSIVE_SCOPED_QUOTA_DIAGNOSTIC')
if __name__=='__main__':unittest.main()
