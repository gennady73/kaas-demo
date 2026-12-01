import copy
import json
from pathlib import Path
import unittest
import hashlib
import tempfile
from qualification_offline import quota_schedule, recovery_screen, reconcile, quota_observations, read_journal

ROOT=Path(__file__).resolve().parents[1]
class QualificationOffline(unittest.TestCase):
    def profile(self):return json.loads((ROOT/'packaging/r3-maintenance-offline/quota.disabled.json').read_text())
    def fixture(self):
        plan={'schema':'r3-payload-plan/v1','mode':'OFFLINE_ONLY','execution_enabled':False,'deployment_enabled':False,'workloads_enabled':False,'maximum_total_seconds':300,'send_cutoff_seconds':240,'planned_original_value_bytes':1000,'records':[{'id':'r','topic':'t','value_bytes':1000,'checksum':'a'*64}]}
        events=[dict(id='r',type=t,elapsed_ms=i,topic='t',partition=0,offset=41 if t!='commit' else 42,value_bytes=1000,checksum='a'*64,durable=True)for i,t in enumerate(['intent','ack','receipt','commit'])]
        return plan,events,{'t':{'committed':42,'log_end':42,'log_start':40,'members':0}}
    def test_budget_and_schedule(self):
        d=quota_schedule(self.profile());self.assertEqual(d['original_value_bytes'],3563000);self.assertLess(d['actors'][0]['last_due_ms'],85000);self.assertLess(d['actors'][1]['last_due_ms'],240000)
    def test_overbudget_and_arming_rejected(self):
        for field,value in [('workloads_enabled',True),('aggregate_max_original_value_bytes',4000001),('current_principal_quota_bytes_per_second',True)]:
            p=self.profile();p[field]=value
            with self.assertRaises(ValueError):quota_schedule(p)
    def test_roundup_not_permitted(self):
        p=self.profile();p['producer_A']['maximum_records']+=1
        with self.assertRaises(ValueError):quota_schedule(p)
    def test_retention_equality_unsafe(self):
        self.assertEqual(recovery_screen(7200,10800,1800,1800)['retention_screen'],'UNSAFE')
    def test_three_hour_outage_leaves_no_catchup_budget(self):
        d=recovery_screen(0,10800,1800,0);self.assertFalse(d['recovery_budget_possible_before_extra_work'])
    def test_boolean_negative_counters_rejected(self):
        for n in [True,-1,1.2]:
            with self.assertRaises(ValueError):recovery_screen(n,0,0,0)
    def test_nonzero_offsets_and_no_runtime_pass(self):
        d=reconcile(*self.fixture());self.assertEqual(d['status'],'OFFLINE_METADATA_LEDGER_COMPLETE');self.assertFalse(d['release_qualified']);self.assertEqual(d['runtime_acceptance'],'NOT_ASSESSED')
    def test_missing_ack_incomplete(self):
        p,e,f=self.fixture();e.pop(1);self.assertEqual(reconcile(p,e,f)['status'],'INCOMPLETE')
    def test_bad_offset_boolean_and_duplicate_and_integrity(self):
        for mutate in [lambda e:e[1].update(offset=True),lambda e:e[2].update(partition=False),lambda e:e[2].update(offset=40),lambda e:e[2].update(checksum='b'*64),lambda e:e.append(e[-1].copy()),lambda e:e[0].update(elapsed_ms=240000),lambda e:e[3].update(durable=False),lambda e:e[2].update(offset=-1)]:
            p,e,f=self.fixture();mutate(e)
            with self.assertRaises(ValueError):reconcile(p,e,f)
    def test_receipt_must_precede_commit(self):
        p,e,f=self.fixture();e.pop(2)
        with self.assertRaises(ValueError):reconcile(p,e,f)
    def test_final_offsets_and_member_boolean(self):
        for field,value in [('committed',41),('log_end',43),('log_start',42),('members',False)]:
            p,e,f=self.fixture();f['t'][field]=value
            with self.assertRaises(ValueError):reconcile(p,e,f)
    def test_redaction_unknown_fields(self):
        p,e,f=self.fixture();e[0]['password']='synthetic-rejected'
        with self.assertRaises(ValueError):reconcile(p,e,f)

    def test_quota_observations_fail_closed(self):
        sample=[{'broker_id':1,'sample_count':2,'average_ms':20}]
        self.assertEqual(quota_observations(1,2,sample,[10]*40,[10]*40,[10]*40)['status'],'INCONCLUSIVE_LEADER_MOVED')
        self.assertEqual(quota_observations(1,1,sample,[10],[10]*40,[10]*40)['status'],'INCONCLUSIVE_INSUFFICIENT_B_SAMPLES')
        self.assertEqual(quota_observations(1,1,[],[10]*40,[10]*40,[10]*40)['status'],'INCONCLUSIVE_NO_MATCHING_THROTTLE')
    def test_quota_criterion_not_acceptance(self):
        d=quota_observations(1,1,[{'broker_id':1,'sample_count':2,'average_ms':20}],[10]*40,[20]*40,[10]*40)
        self.assertEqual(d['status'],'PROPOSED_CRITERION_MATCHED');self.assertFalse(d['criterion_accepted']);self.assertFalse(d['release_qualified'])
    def test_quota_boolean_or_nan_rejected(self):
        for sample in [{'broker_id':True,'sample_count':2,'average_ms':1},{'broker_id':1,'sample_count':-1,'average_ms':1},{'broker_id':1,'sample_count':2,'average_ms':float('nan')}]:
            with self.assertRaises(ValueError):quota_observations(1,1,[sample],[10]*40,[10]*40,[10]*40)

    def test_export_chain_seal_and_corruption(self):
        body=json.dumps(self.fixture()[1][0]);line=(json.dumps({'sequence':0,'run_id':'r','plan_sha256':'a'*64,'previous_sha256':'0'*64,'event_json':body,'event_sha256':hashlib.sha256(body.encode()).hexdigest()})+'\n').encode()
        seal={'bytes':len(line),'sha256':hashlib.sha256(line).hexdigest(),'events':1}
        with tempfile.TemporaryDirectory()as td:
            p=Path(td)/'journal';p.write_bytes(line)
            self.assertEqual(len(read_journal(p,'r','a'*64,seal)),1)
            with self.assertRaises(ValueError):read_journal(p,'other','a'*64,seal)
            p.write_bytes(line+b' ')
            with self.assertRaises(ValueError):read_journal(p,'r','a'*64,seal)

if __name__=='__main__':unittest.main()
