# Passive historical sampling-gap evidence; do not infer a maintenance/power/root cause.
end=int(time.time());start=end-86400;query='timestamp(up'+selector+')'
params={'query':query,'start':start,'end':end,'step':60}
with opener.open(urllib.request.Request(HOST+'/api/v1/query_range?'+urllib.parse.urlencode(params),headers={'Authorization':'Bearer '+session_token}),timeout=20)as response:data=json.loads(response.read(1048576));status=response.status
assert data.get('status')=='success';save('monitoring-history-gap-source',{'query':params,'HTTP_status':status,'response':data,'read_only':True})
series=[]
for row in data['data']['result']:
 values=row['values'];gaps=[]
 for previous,current in zip(values,values[1:]):
  if float(current[0])-float(previous[0])>120:
   gaps.append({'last_evaluation_UTC':datetime.datetime.fromtimestamp(float(previous[0]),datetime.timezone.utc).isoformat(),'next_evaluation_UTC':datetime.datetime.fromtimestamp(float(current[0]),datetime.timezone.utc).isoformat(),'evaluation_gap_seconds':float(current[0])-float(previous[0]),'last_scrape_timestamp_before_gap':float(previous[1]),'next_scrape_timestamp_after_gap':float(current[1])})
 series.append({'pod':row['metric'].get('pod'),'instance':row['metric'].get('instance'),'retained_evaluation_points':len(values),'gaps_over120seconds':gaps})
save('monitoring-history-gap-conclusion',{'status':'PASSIVE_MONITORING_HISTORY_GAPS_RECORDED','series':series,'step_seconds':60,'range_seconds':86400,'meaning':'Absent returned metric evaluations are monitoring-visibility gaps, not proof of broker outage, data loss or a specific maintenance cause. Prometheus lookback and HA dedup semantics bound precision; not a wire-level uptime measurement.','current_readiness':'Three targets up/fresh at prior recorded observation','producer_consumer_24hPASS':False,'data_or_config_changes':False})
print('Historical monitoring gaps recorded without inferring downtime cause or data loss',flush=True)
