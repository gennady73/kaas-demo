# Direct selectors preserve source sample timestamps; avoid timestamp(label_replace(...)) transformations.
direct_ages=[]
for name in [n for n in record_names if n!='kaas:evidence_series_missing']:
 samples=query('direct-age-'+name.replace(':','-'),'time() - timestamp('+name+'{kaas_service="kaas-dev",kaas_use="dashboard-only"})')
 assert samples and all(0<=float(s['value'][1])<=90 for s in samples),'recording_stale_'+name
 direct_ages.append({'recording':name,'ages_seconds':[float(s['value'][1])for s in samples]})
save('recording-direct-selector-freshness',{'status':'EIGHT_HEALTHY_MATERIALIZED_NAMES_DIRECT_SELECTOR_FRESH','observations':direct_ages,'max_age_seconds':max(v for x in direct_ages for v in x['ages_seconds']),'guard_empty_healthy':True,'direct_selector_avoids_transformed_timestamp_ambiguity':True})
r=json.loads((O/'recording-values-verified.json').read_text());r['max_sample_age_seconds']=max(v for x in direct_ages for v in x['ages_seconds']);r['authoritative_freshness_receipt']='recording-direct-selector-freshness.json';save('recording-values-verified',r)
print('Directsamplefreshnessverifiedfor8materializednames;actualmaxage',r['max_sample_age_seconds'],flush=True)
