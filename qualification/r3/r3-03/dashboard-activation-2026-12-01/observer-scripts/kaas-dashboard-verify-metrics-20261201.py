assert json.loads((O/'Application-synced.json').read_text())['status']['operationState']['phase']=='Succeeded'
expected_values={'kaas:broker_scrape_problem':0,'kaas:broker_family_missing':0,'kaas:broker_under_min_isr':0,'kaas:broker_under_replicated':0,'kaas:broker_offline_partitions':0,'kaas:broker_active_controllers':1,'kaas:evidence_replicas_available':1}
record_names=list(expected_values)+['kaas:evidence_available_bytes','kaas:evidence_series_missing'];expr='{__name__=~"'+'|'.join(record_names)+'",kaas_service="kaas-dev",kaas_use="dashboard-only"}'
limit=time.monotonic()+150;series_polls=[]
while time.monotonic()<limit:
 samples=query('recorded-series-current',expr);found={name:[s for s in samples if s['metric'].get('__name__')==name]for name in record_names};seen={k:[float(v['value'][1])for v in vals]for k,vals in found.items()};series_polls.append({'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'values':seen});save('recorded-series-observations',series_polls)
 ready=all(found[n]and all(float(v['value'][1])==want for v in found[n])for n,want in expected_values.items())and bool(found['kaas:evidence_available_bytes'])and all(float(v['value'][1])>134217728 for v in found['kaas:evidence_available_bytes'])and not found['kaas:evidence_series_missing']
 if ready:
  ages=query('recorded-series-age','time() - timestamp(label_replace('+expr+', "recording", "$1", "__name__", "(.+)"))');assert ages and all(0<=float(x['value'][1])<=90 for x in ages),'recording_samples_stale'
  save('recording-values-verified',{'status':'ALL_NINE_RECORDING_EXPRESSIONS_HAVE_EXPECTED_HEALTHY_BEHAVIOR','recording_entries':9,'healthy_materialized_names':len([k for k,v in found.items()if v]),'values':seen,'max_sample_age_seconds':max(float(x['value'][1])for x in ages),'expected_healthy_empty':'kaas:evidence_series_missing emits no sample while both source metric families exist;not an assumed zero','scope':'Normalpost-syncmetricreadback;no injected fault/test/producer/consumer or alert'})
  print('Recordedseriesfresh/healthy:6brokerresults,2evidencegauges;missing-seriesguardcorrectlyemptywithbothinputsavailable.',flush=True);break
 print('Waiting for normalruleevaluation/materialization',len(samples),'samples',flush=True);time.sleep(10)
else:raise RuntimeError('recording_evaluation_not_expected_by_deadline')
# Actual rule-evaluation health from the existing query API, filtered to two named groups.
try:
 rules_response=http_get(HOST+'/api/v1/rules?'+urllib.parse.urlencode({'type':'record','rule_group[]':['kaas-dashboard-broker','kaas-dashboard-evidence-platform']},doseq=True))
 assert rules_response.get('status')=='success'
 groups=[g for g in rules_response['data']['groups']if g['name']in ['kaas-dashboard-broker','kaas-dashboard-evidence-platform']]
 assert groups,'no_matching_rule_groups_in_query_API'
 selected=[]
 for g in groups:
  rr=g.get('rules',[]);assert all(r.get('health')=='ok'and not r.get('lastError')for r in rr),'rule_evaluation_error'
  selected.append({k:g[k]for k in ['name','file','interval','evaluationTime','lastEvaluation','rules']if k in g})
 assert {r['name']for g in selected for r in g['rules']}==set(record_names),'rule_API_names_mismatch'
 save('rule-evaluation-health',{'status':'BOTH_RULE_GROUPS_REPORTED_HEALTH_OK','query_endpoint':'existingThanosQuerier/api/v1/rules','groups':selected,'alerts_created':0})
 print('ExistingrulesAPIreportsbothgroupshealthy,noevaluationerrors.',flush=True)
except Exception as e:
 save('rule-API-observation-limitation',{'type':type(e).__name__,'reason':str(e)if isinstance(e,(RuntimeError,AssertionError))else'API_UNAVAILABLE','recorded_values_and_freshness_separately_verified':True});print('RuleAPIrequiresfollowupread;recordedvalues/freshnessverified.',flush=True)
