import re,math
metric_rows=[];seen={};stop_reason=None;run_start=runtime['job_start_unix_ms'];finished=False
# Finite observation loop; all data production is confined to the one Job.
for tick in range(34):
 elapsed=int(time.time()*1000)-run_start
 if elapsed>315000:stop_reason='WALL_BOUND';break
 try:
  rows=fetchmetrics();metric_rows.append({'elapsed_ms':elapsed,'scrapes':rows});save('typed-metric-observations',metric_rows)
  for row in rows:
   if row['broker']!='kaas-dev-dual-role-'+str(plan['broker']):continue
   for line in row['lines']:
    if not line.startswith('kaas_kafka_quota_'):continue
    match=re.fullmatch(r'(kaas_kafka_quota_[a-z_]+)\{([^}]*)\}\s+(\S+)',line);assert match,'metric parse'
    family,labelraw,value=match.groups();labels=dict(re.findall(r'([a-z_]+)="([^"]*)"',labelraw));assert labels.get('quota_scope')=='user';assert labels.get('quota_user') in ['kaas-sbx-a-producer','kaas-sbx-a-consumer','kaas-sbx-b-producer','kaas-sbx-b-consumer'];n=float(value)
    if math.isfinite(n):assert n>=0,'negative quota sensor'
    seen[(labels['quota_user'],labels['quota_type'],family)]={'value':value,'elapsed_ms':elapsed}
  for principal,deadline in plan['typed_measurement_contract']['require_active_user_samples_by_ms'].items():
   if elapsed<deadline:continue
   typ='Produce' if principal.endswith('producer') else 'Fetch'
   for family,quota_type in [('kaas_kafka_quota_byte_rate',typ),('kaas_kafka_quota_request_time_percent','Request')]:
    sample=seen.get((principal,quota_type,family));assert sample and math.isfinite(float(sample['value'])) and elapsed-sample['elapsed_ms']<20000,'missing typed instrumentation '+principal+' '+family
  if tick%2==0:
   j=get('job','kaas-demo',R305_JOB);pods=get('pods','kaas-demo')['items'];ps=[p for p in pods if p['metadata'].get('labels',{}).get('job-name')==R305_JOB];save('lifecycle-latest',{'job':meta(j),'job_status':j.get('status',{}),'Pods':[{'metadata':meta(p),'status':p['status']}for p in ps]})
   print('FOLLOWUP_PROGRESS',elapsed,'ms','quota_entities',len(seen),'job',j.get('status',{}).get('succeeded',0),j.get('status',{}).get('failed',0),flush=True)
   if j.get('status',{}).get('succeeded') or j.get('status',{}).get('failed'):finished=True;break
 except Exception as error:
  stop_reason=type(error).__name__+':'+str(error)[:200];break
 time.sleep(8)
save('collector-completion',{'finished':finished,'stop_reason':stop_reason,'scrape_sets':len(metric_rows),'live_run_attempts':1,'automatic_retry':False})
if stop_reason:
 j=get('job','kaas-demo',R305_JOB);patch={'metadata':{'resourceVersion':j['metadata']['resourceVersion']},'spec':{'suspend':True}}
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','patch','job',R305_JOB,'-n','kaas-demo','--type=merge','-p',json.dumps(patch),'-o','json'],env=ENV,capture_output=True,pass_fds=(fd,),timeout=20);save('instrumentation-stop',{'reason':stop_reason,'patch_returncode':p.returncode});assert p.returncode==0
 print('FOLLOWUP_STOPPED_NO_RETRY',stop_reason,flush=True)
else:print('FOLLOWUP_FINISHED',finished,flush=True)
