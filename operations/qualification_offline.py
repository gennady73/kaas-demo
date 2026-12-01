#!/usr/bin/env python3
"""Pure local planning/reconciliation. No cluster, credential or network client.

A consistent synthetic ledger is never a live PASS or release authorization.
"""
import argparse
import hashlib
import json
import re
import math
from pathlib import Path


def integer(x, minimum=0):
    if type(x) is not int or x < minimum or x > 9007199254740991:
        raise ValueError('invalid_integer')
    return x


def disabled(d):
    for key in ('execution_enabled', 'deployment_enabled', 'workloads_enabled'):
        if d.get(key) is not False:
            raise ValueError('disabled_flags_required')


def quota_schedule(p):
    disabled(p)
    total = 0
    rows = []
    for key, start, duration in [('producer_A', 65, 20), ('producer_B_control', 45, 195)]:
        q = p[key]
        rate = integer(q['offered_value_bytes_per_second'], 1)
        count = integer(q['maximum_records'], 1)
        if integer(q.get('offer_seconds',q.get('seconds_max')),1)!=duration:raise ValueError('actor_duration')
        value = integer(p['value_bytes'], 1)
        if count != rate * duration // value or q['maximum_original_value_bytes'] != count * value:
            raise ValueError('offered_budget_mismatch')
        total += count * value
        # Exact rational schedule avoids rounding up to an extra original.
        rows.append({'actor':key, 'records':count, 'value_bytes':count * value,
                     'first_due_ms':start*1000 + duration*1000/(2*count),
                     'last_due_ms':(start+duration)*1000 - duration*1000/(2*count),
                     'interval_ms':duration*1000/count,
                     'formula':'start_ms + (i+0.5)*duration_ms/records; 0 <= i < records'})
    if total != p['aggregate_max_original_value_bytes'] or total > p['producer_original_value_budget_decimal_bytes_max']:
        raise ValueError('aggregate_budget')
    if p['duration_seconds_max'] != 300 or p['current_principal_quota_bytes_per_second'] != 65536:
        raise ValueError('unsupported_scope')
    return {'status':'OFFLINE_SCHEDULE_COMPILED', 'execution_enabled':False,
            'runtime_acceptance':'NOT_ASSESSED', 'release_qualified':False,
            'original_value_bytes':total, 'consumer_bytes_are_new_ingestion':False,
            'actors':rows, 'fairness_criterion_status':'PROPOSED_NOT_ACCEPTED'}


def recovery_screen(oldest_s, outage_s, catchup_s, safety_s, history_s=21600):
    terms=[integer(x) for x in (oldest_s, outage_s, catchup_s, safety_s)]
    history_s=integer(history_s,1)
    elapsed=terms[1]+terms[2]
    return {'status':'DERIVED_NOT_RUNTIME_EVIDENCE', 'retention_margin_seconds':history_s-sum(terms),
            'retention_screen':'POSITIVE_MARGIN_NOT_NO_LOSS_PROOF' if sum(terms)<history_s else 'UNSAFE',
            'recovery_before_stability_and_reconciliation_seconds':elapsed,
            'remaining_within_3h_for_stability_and_reconciliation_seconds':10800-elapsed,
            'recovery_budget_possible_before_extra_work':elapsed<=10800,
            'effective_history_assumed_not_measured':True, 'release_qualified':False}


def reconcile(plan, events, final):
    """Independent finite metadata join, NOT a raw-byte/provenance attestation.

    Receipt checksum is checked against expected generator metadata; a future
    native binder must hash actual received raw bytes before persisting receipt.
    One partition per selected topic, receipt-before-explicit-next-offset-commit.
    """
    if plan.get('schema') != 'r3-payload-plan/v1' or plan.get('mode') != 'OFFLINE_ONLY':
        raise ValueError('unsupported_plan')
    disabled(plan)
    records={r['id']:r for r in plan['records']}
    if len(records)!=len(plan['records']) or not 1<=len(records)<=8:
        raise ValueError('record_identity')
    if sum(integer(r['value_bytes'],1000) for r in records.values())!=integer(plan['planned_original_value_bytes']):
        raise ValueError('plan_budget')
    for r in records.values():
        if r['value_bytes']>2097152 or not re.fullmatch('[a-f0-9]{64}',r['checksum']):
            raise ValueError('record_shape')
    state={rid:{} for rid in records}
    last=-1
    seen_offsets=set()
    for e in events:
        if set(e) - {'id','type','elapsed_ms','topic','partition','offset','value_bytes','checksum','durable'}:
            raise ValueError('unexpected_event_field')
        rid=e['id'];r=records.get(rid)
        if r is None or e['type'] not in ('intent','ack','receipt','commit'):
            raise ValueError('unexpected_event')
        now=integer(e['elapsed_ms']);kind=e['type'];s=state[rid]
        if now<last or now>plan['maximum_total_seconds']*1000 or kind in s:
            raise ValueError('clock_or_duplicate_event')
        last=now
        if e['topic']!=r['topic'] or e.get('durable') is not True:
            raise ValueError('topic_or_durable_evidence')
        if kind=='intent':
            if now>=plan['send_cutoff_seconds']*1000 or e['value_bytes']!=r['value_bytes'] or e['checksum']!=r['checksum']:
                raise ValueError('intent_budget_or_identity')
        else:
            if 'intent' not in s or integer(e['partition'])!=0:
                raise ValueError('missing_intent_or_partition')
            offset=integer(e['offset'])
            if kind=='ack':
                if 'receipt'in s and s['receipt']['offset']!=offset:raise ValueError('ack_receipt_offset')
            elif kind=='receipt':
                pos=(r['topic'],offset)
                if pos in seen_offsets or e['checksum']!=r['checksum'] or e['value_bytes']!=r['value_bytes']:
                    raise ValueError('receipt_integrity_or_offset_collision')
                if 'ack'in s and s['ack']['offset']!=offset:raise ValueError('ack_receipt_offset')
                seen_offsets.add(pos)
            elif kind=='commit':
                if 'receipt'not in s or offset!=s['receipt']['offset']+1:
                    raise ValueError('commit_without_receipt_or_wrong_next_offset')
        s[kind]=e
    complete=all(set(s)=={'intent','ack','receipt','commit'}for s in state.values())
    topics={r['topic']for r in records.values()}
    if set(final)!=topics:raise ValueError('final_topic_set')
    for topic in topics:
        f=final[topic]
        for key in ['committed','log_end','log_start']:integer(f[key])
        if f.get('members')!=0 or type(f.get('members'))is not int:
            raise ValueError('group_not_quiescent')
        positions=[s['receipt']['offset']for rid,s in state.items()if records[rid]['topic']==topic and 'receipt'in s]
        if not positions:complete=False;continue
        if f['log_start']>min(positions) or f['committed']!=max(positions)+1 or f['log_end']!=max(positions)+1:
            raise ValueError('final_offset_or_retention_mismatch')
    return {'status':'OFFLINE_METADATA_LEDGER_COMPLETE'if complete else'INCOMPLETE',
            'expected_records':len(records),'expected_original_value_bytes':sum(r['value_bytes']for r in records.values()),
            'complete_records':sum(set(s)=={'intent','ack','receipt','commit'}for s in state.values()),
            'raw_value_validation':'REQUIRES_NATIVE_BINDER_HASH_OF_RECEIVED_BYTES',
            'broker_provenance_and_durable_custody':'NOT_ATTESTED_BY_THIS_LOCAL_TOOL',
            'runtime_acceptance':'NOT_ASSESSED','release_qualified':False,'execution_enabled':False}


def read_journal(path, run_id, plan_hash, seal):
    """Verify sealed local metadata export bytes and chain; no live IO."""
    raw=Path(path).read_bytes()
    if len(raw)>64*1024*1024 or len(raw)!=integer(seal['bytes']) or hashlib.sha256(raw).hexdigest()!=seal['sha256']:
        raise ValueError('journal_seal')
    previous='0'*64;events=[]
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate_json_key')
            d[k]=v
        return d
    for index,line in enumerate(raw.splitlines(keepends=True)):
        if index>=20000 or len(line)>8192 or not line.endswith(b'\n'):raise ValueError('journal_bound')
        row=json.loads(line,object_pairs_hook=unique)
        if set(row)!={'sequence','run_id','plan_sha256','previous_sha256','event_json','event_sha256'}:
            raise ValueError('journal_shape')
        if integer(row['sequence'])!=index or row['run_id']!=run_id or row['plan_sha256']!=plan_hash or row['previous_sha256']!=previous:
            raise ValueError('journal_identity_chain')
        body=row['event_json'].encode()
        if len(body)>4096 or hashlib.sha256(body).hexdigest()!=row['event_sha256']:raise ValueError('journal_event_hash')
        events.append(json.loads(body,object_pairs_hook=unique));previous=hashlib.sha256(line).hexdigest()
    if len(events)!=integer(seal['events']):raise ValueError('journal_count')
    return events


def quota_observations(before_broker, after_broker, samples, baseline_ms, impact_ms, recovery_ms):
    """Apply a proposed diagnostic criterion, never production/SLO acceptance."""
    integer(before_broker); integer(after_broker)
    if before_broker != after_broker:
        return {'status':'INCONCLUSIVE_LEADER_MOVED','runtime_acceptance':'NOT_ASSESSED'}
    stages=[baseline_ms,impact_ms,recovery_ms]
    for values in stages:
        for v in values:integer(v)
    if any(len(values)<30 for values in stages):
        return {'status':'INCONCLUSIVE_INSUFFICIENT_B_SAMPLES','runtime_acceptance':'NOT_ASSESSED'}
    positive=False
    for sample in samples:
        integer(sample['broker_id']); integer(sample['sample_count'],1)
        if type(sample['average_ms'])not in (int,float) or sample['average_ms']<0 or not math.isfinite(sample['average_ms']):
            raise ValueError('invalid_throttle')
        if sample['broker_id']==before_broker and sample['average_ms']>0:positive=True
    if not positive:return {'status':'INCONCLUSIVE_NO_MATCHING_THROTTLE','runtime_acceptance':'NOT_ASSESSED'}
    def p95(v):return sorted(v)[(95*len(v)+99)//100-1]
    limit=max(2*p95(baseline_ms),1000)
    return {'status':'PROPOSED_CRITERION_MATCHED'if p95(impact_ms)<=limit and p95(recovery_ms)<=limit else'PROPOSED_CRITERION_EXCEEDED',
            'B_baseline_p95_ms':p95(baseline_ms),'B_impact_p95_ms':p95(impact_ms),'B_recovery_p95_ms':p95(recovery_ms),'B_proposed_limit_ms':limit,
            'minimum_sample_count':30,'criterion_accepted':False,'runtime_acceptance':'NOT_ASSESSED','release_qualified':False,
            'limits':'Requires separate per-role/principal/broker/source-window and offered-vs-ACK verification plus full record reconciliation; this function does not prove them.'}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('quota_profile',type=Path)
    args=ap.parse_args()
    try:result=quota_schedule(json.loads(args.quota_profile.read_text()))
    except (ValueError,KeyError,TypeError,OSError):ap.exit(2,'offline_profile_invalid\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
