#!/usr/bin/env python3
"""Supplement saved R3-05 evidence. Offline only; never changes its original verdict."""
import argparse, hashlib, json, math
from pathlib import Path
from audit import audit, read, traces
BATCH_HEADER_BYTES=sum([8,4,4,1,4,2,4,8,8,8,2,4,4])
def uint(x):
 if type(x)is not int or x<0:raise ValueError('nonnegative_integer_required')
 return x
def contained_window(rows,window_ms=10000):
 """Only events whose entire invoke/ACK interval lies inside the half-open window."""
 uint(window_ms)
 if window_ms==0:raise ValueError('zero_window')
 parsed=[]
 for d in rows:
  t,a=uint(d['invoke_ms']),uint(d['ack_ms']);v=uint(d['value_bytes']);key=d['id']
  if a<t or not isinstance(key,str)or not key:raise ValueError('invalid_delivery')
  parsed.append((t,a,v,len(key.encode('utf-8'))))
 best={'start_ms':None,'end_ms':None,'records':0,'original_value_bytes':0,'UTF8_key_bytes':0,'batch_header_lower_bound_bytes':0,'protocol_lower_bound_bytes':0}
 for start in sorted({t for t,_,_,_ in parsed}):
  chosen=[(v,k)for t,a,v,k in parsed if t>=start and a<start+window_ms]
  value=sum(v for v,k in chosen);keys=sum(k for v,k in chosen);header=len(chosen)*BATCH_HEADER_BYTES;total=value+keys+header
  if total>best['protocol_lower_bound_bytes']:best={'start_ms':start,'end_ms':start+window_ms,'records':len(chosen),'original_value_bytes':value,'UTF8_key_bytes':keys,'batch_header_lower_bound_bytes':header,'protocol_lower_bound_bytes':total}
 return best

def review(directory):
 E=Path(directory);original=audit(E);p=read(E/'plan.json');events=traces((E/'client.log').read_text())['DELIVERY'];rows=[d for d in events if d['role']in ['A1','A2']];window=contained_window(rows)
 return {'schema':'r305-measurement-supplement/v1','status':'ACCOUNTING_MISMATCH_EXPLAINED_TYPED_ATTRIBUTION_REMAINS_OPEN','input_audit_status':original['status'],'original_capsule_modified':False,'original_audit_promoted':False,'source_backed_batch_header_bytes':BATCH_HEADER_BYTES,'assumptions':['Pinned native producer compression=none, queue capacity1, sequential actual delivery ACK per handle, zero application retries','Each record therefore occupies its own batch; one61-byte header charged per record','Broker Produce handling/charging lies within application invoke and actual delivery ACK; use fully contained intervals only'],'window':window,'nominal_quota_times_10s_bytes':p['producer_quota']*10,'protocol_lower_bound_exceeds_nominal_10s_amount':window['protocol_lower_bound_bytes']>p['producer_quota']*10,'lower_bound_is_wire_capture':False,'lower_bound_is_broker_quota_sensor_reading':False,'quota_window_boundary_and_smoothing_reconstructed':False,'positive_throttle_is_byte_quota_proof':False,'typed_byte_vs_request_attribution':'OPEN_REQUIRES_SEPARATE_BROKER_QUOTA_METRICS','combined_fairness_result_reused':original['B_fairness_criterion_matched'],'missing_duplicate_checksum_mismatches':original['missing_duplicate_checksum_mismatches'],'live_tests_run':0,'next_workload_armed':False,'release_qualified':False}
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('capsule',type=Path);args=ap.parse_args();print(json.dumps(review(args.capsule),indent=2))
