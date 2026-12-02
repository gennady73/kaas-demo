#!/usr/bin/env python3
"""Offline summary of the one bounded run's typed broker metrics; no network IO."""
import json,math,re,sys
from pathlib import Path

def review(path):
    path=Path(path);plan=json.loads((path/'plan.json').read_text());rows=json.loads((path/'typed-metric-observations.json').read_text());series={}
    for tick in rows:
        for scrape in tick['scrapes']:
            if scrape['broker']!='kaas-dev-dual-role-'+str(plan['broker']):continue
            for line in scrape['lines']:
                if not line.startswith('kaas_kafka_quota_'):continue
                match=re.fullmatch(r'(kaas_kafka_quota_[a-z_]+)\{([^}]*)\}\s+(\S+)',line)
                assert match,'metric format'
                family,rawlabels,raw=match.groups();labels=dict(re.findall(r'([a-z_]+)="([^"]*)"',rawlabels));user=labels['quota_user'];typ=labels['quota_type'];assert labels['quota_scope']=='user'
                assert user in ['kaas-sbx-a-producer','kaas-sbx-a-consumer','kaas-sbx-b-producer','kaas-sbx-b-consumer']
                value=float(raw);assert not math.isfinite(value) or value>=0
                key=(user,typ,family);series.setdefault(key,[]).append({'elapsed_ms':tick['elapsed_ms'],'value':value if math.isfinite(value) else None,'scrape_start_unix_ms':scrape['request_start_unix_ms'],'scrape_response_unix_ms':scrape['response_unix_ms']})
    summaries=[]
    for (user,typ,family),samples in sorted(series.items()):
        finite=[s['value']for s in samples if s['value'] is not None];positive=[s['elapsed_ms']for s in samples if s['value'] is not None and s['value']>0]
        summaries.append({'user':user,'quota_type':typ,'family':family,'finite_samples':len(finite),'undefined_samples':sum(s['value'] is None for s in samples),'maximum':max(finite)if finite else None,'first_positive_elapsed_ms':min(positive)if positive else None,'last_positive_elapsed_ms':max(positive)if positive else None})
    positives={}
    for user,typ,start,end in [('kaas-sbx-a-producer','Produce',65000,145000),('kaas-sbx-a-consumer','Fetch',145000,260000)]:
        for qt in [typ,'Request']:
            samples=series.get((user,qt,'kaas_kafka_quota_throttle_time_milliseconds'),[])
            positives[user+'/'+qt]=any(s['value'] is not None and s['value']>0 and start<=s['elapsed_ms']<end for s in samples)
    return {'schema':'r305-typed-observation-review/v1','selected_broker':plan['broker'],'scrape_sets':len(rows),'series':summaries,'positive_throttle_in_matching_phase':positives,'producer_byte_throttle_observed':positives['kaas-sbx-a-producer/Produce'],'consumer_byte_throttle_observed':positives['kaas-sbx-a-consumer/Fetch'],'request_throttling_observed':any(positives[u+'/Request']for u in ['kaas-sbx-a-producer','kaas-sbx-a-consumer']),'undefined_is_zero':False,'exclusive_per_request_causality_proven':False,'limits':['Typed broker gauges are sampled averages with their own smoothing windows; not packet capture or per-request event tracing.','Undefined averages remain undefined and cannot establish a zero-throttle negative control.','Before/after shared leader stability plus selected-broker samples does not prove absence of transient leader churn.']}

if __name__=='__main__':print(json.dumps(review(sys.argv[1]),indent=2,allow_nan=False))
