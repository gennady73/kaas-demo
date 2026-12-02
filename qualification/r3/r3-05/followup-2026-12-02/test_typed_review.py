import importlib.util,json,tempfile,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('typed_review',Path(__file__).with_name('typed_review.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class TypedReviewTests(unittest.TestCase):
    def execute(self,lines):
        with tempfile.TemporaryDirectory()as temp:
            p=Path(temp);(p/'plan.json').write_text(json.dumps({'broker':0}));(p/'typed-metric-observations.json').write_text(json.dumps([{'elapsed_ms':80000,'scrapes':[{'broker':'kaas-dev-dual-role-0','request_start_unix_ms':1,'response_unix_ms':2,'lines':lines}]}]));return m.review(p)
    def test_typed_produce_is_distinct_from_request_and_undefined(self):
        r=self.execute(['kaas_kafka_quota_throttle_time_milliseconds{quota_scope="user",quota_type="Produce",quota_user="kaas-sbx-a-producer"} 12','kaas_kafka_quota_throttle_time_milliseconds{quota_scope="user",quota_type="Request",quota_user="kaas-sbx-a-producer"} NaN'])
        self.assertTrue(r['producer_byte_throttle_observed']);self.assertFalse(r['request_throttling_observed']);self.assertFalse(r['undefined_is_zero']);self.assertTrue(any(s['maximum'] is None and s['undefined_samples']==1 for s in r['series']))
    def test_wrong_user_fails_closed(self):
        with self.assertRaises(AssertionError):self.execute(['kaas_kafka_quota_byte_rate{quota_scope="user",quota_type="Produce",quota_user="other"} 1'])
    def test_negative_gauge_rejected(self):
        with self.assertRaises(AssertionError):self.execute(['kaas_kafka_quota_byte_rate{quota_scope="user",quota_type="Produce",quota_user="kaas-sbx-a-producer"} -1'])
if __name__=='__main__':unittest.main()
