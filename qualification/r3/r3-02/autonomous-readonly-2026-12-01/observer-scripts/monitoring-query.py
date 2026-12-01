import urllib.request,urllib.parse,urllib.error,ssl
public=get('configmap','openshift-config-managed','default-ingress-cert');save('monitoring-public-ingress-CA',public)
ctx=ssl.create_default_context(cafile=str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt'));ctx.load_verify_locations(cadata=public['data']['ca-bundle.crt'])
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx),NoRedirect())
HOST='https://'+route['spec']['host'];assert HOST=='https://thanos-querier-openshift-monitoring.apps.ocp.rddgh.sandbox3088.opentlc.com'
selector='{namespace="kaas-kafka",kaas_cluster="kaas-dev",kaas_component="broker"}'
queries={'up':'up'+selector,'freshness':'time() - timestamp(up'+selector+')','minimum_5m':'min_over_time(up'+selector+'[5m])','samples_5m':'count_over_time(up'+selector+'[5m])','gauges':'{__name__=~"kafka_server_replicamanager_underreplicatedpartitions|kafka_server_replicamanager_offlinepartitionscount|kafka_controller_kafkacontroller_activecontrollercount|kafka_controller_kafkacontroller_offlinepartitionscount|kafka_server_replicamanager_underisrpartitioncount",namespace="kaas-kafka",kaas_cluster="kaas-dev",kaas_component="broker"}'}
observed={}
for name,query in queries.items():
 url=HOST+'/api/v1/query?'+urllib.parse.urlencode({'query':query})
 request=urllib.request.Request(url,headers={'Authorization':'Bearer '+session_token})
 try:
  with opener.open(request,timeout=15)as response:status=response.status;data=json.loads(response.read(1048576))
 except Exception as e:
  save('monitoring-query-failure',{'name':name,'error_type':type(e).__name__,'credential_saved':False});raise RuntimeError('monitoring_read_only_query_failed')from None
 assert data.get('status')=='success';observed[name]=data;save('monitoring-query-'+name,{'query':query,'HTTP_status':status,'response':data,'credential_saved':False})
up=observed['up']['data']['result'];fresh=observed['freshness']['data']['result'];mins=observed['minimum_5m']['data']['result'];counts=observed['samples_5m']['data']['result']
assert len(up)==len(fresh)==len(mins)==len(counts)==3 and all(float(x['value'][1])==1 for x in up)and all(0<=float(x['value'][1])<=75 for x in fresh)
save('monitoring-query-conclusion',{'status':'FRESH_THREE_BROKER_COLLECTION_PASS','target_count':3,'all_up':True,'max_sample_age_seconds':max(float(x['value'][1])for x in fresh),'five_minute_min_up':[float(x['value'][1])for x in mins],'five_minute_sample_counts':[float(x['value'][1])for x in counts],'gauge_series':len(observed['gauges']['data']['result']),'metrics_retention':'24h from currentPrometheusCR','query_scope':'Fresh readiness and existing 5min history, not a replayed load or fault/stability campaign','live_KaaS_alert_rules':len(rules['items']),'external_notifications_sent':False,'config_changes':False,'Kafka_topic_data':False,'tokens_saved':False})
print('Read-only metrics query: three current broker targetsup/fresh, historical5min window captured; no rules or alerts changed',flush=True)
