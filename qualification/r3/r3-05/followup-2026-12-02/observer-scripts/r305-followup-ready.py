E=O;P=G/'packaging/r3-quota';save('all-jobs-before',[{'name':j['metadata']['name'],'uid':j['metadata']['uid'],'rv':j['metadata']['resourceVersion'],'suspend':j['spec'].get('suspend',False),'active':j.get('status',{}).get('active',0)} for j in get('jobs','kaas-demo')['items']]);assert all(j.get('status',{}).get('active',0)==0 for j in get('jobs','kaas-demo')['items'])
k=get('kafka','kaas-kafka','kaas-dev');assert k['metadata']['generation']==k['status']['observedGeneration'];assert any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions']);save('Kafka-before',{'metadata':meta(k),'spec':k['spec'],'status':k['status']})
users=[u for u in get('kafkausers','kaas-kafka')['items'] if u['metadata']['name'].startswith(('kaas-sbx-a-','kaas-sbx-b-'))];assert len(users)==4
for u in users:assert u['spec']['quotas']['producerByteRate']==65536 and u['spec']['quotas']['consumerByteRate']==(262144 if u['metadata']['name'].endswith('-consumer')else 65536)and u['spec']['quotas']['requestPercentage']==5 and any(c['type']=='Ready'and c['status']=='True'for c in u['status']['conditions'])
save('tenant-users-before',[{'metadata':meta(u),'spec':u['spec'],'status':u['status']}for u in users]);brokers=[p for p in get('pods','kaas-kafka')['items']if p['metadata']['name'].startswith('kaas-dev-dual-role-')];assert len(brokers)==3 and all(all(c['ready']for c in p['status']['containerStatuses'])for p in brokers);save('broker-Pods-before',[{'metadata':meta(p),'annotations':p['metadata'].get('annotations',{}),'containers':p['status']['containerStatuses']}for p in brokers])
a=get('application','openshift-gitops','kaas-demo-observability');expected=yaml.safe_load((G/'packaging/r3-quota-metrics/activation/forward/application.yaml.disabled').read_text())['spec'];assert a['spec']==expected and a['status']['sync']['status']=='Synced' and a['status']['health']['status']=='Healthy';save('monitoring-Application',{'metadata':meta(a),'spec':a['spec'],'status':a['status']})
cm=get('configmap','kaas-kafka','kaas-dev-r3-jmx-metrics');assert hashlib.sha256(cm['data']['metrics.yml'].encode()).hexdigest()=='aaa220b84f530474d3664b2181b39d60277c7b67da35c051c97b0d76874e8cc7'
context=ssl.create_default_context(cafile=str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt'));base='https://api.ocp.rddgh.sandbox3088.opentlc.com:6443';http=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=context))
def fetchmetrics():
 result=[]
 for p in brokers:
  start=time.time();url=base+'/api/v1/namespaces/kaas-kafka/pods/'+p['metadata']['name']+':9404/proxy/metrics'
  with http.open(urllib.request.Request(url,headers={'Authorization':'Bearer '+session_token}),timeout=12)as response:raw=response.read().decode()
  result.append({'broker':p['metadata']['name'],'request_start_unix_ms':round(start*1000),'response_unix_ms':round(time.time()*1000),'lines':[l for l in raw.splitlines() if l.startswith(('kaas_kafka_quota_','jmx_config_reload_','jmx_scrape_error','kafka_server_replicamanager_','kafka_controller_kafkacontroller_'))]})
 for row in result:
  assert any(l.startswith('jmx_scrape_error ')and float(l.split()[-1])==0 for l in row['lines']);assert any(l.startswith('jmx_config_reload_success_total ')and float(l.split()[-1])>=1 for l in row['lines']);assert not any(l.startswith('jmx_config_reload_failure_total ')and float(l.split()[-1])>0 for l in row['lines'])
 return result
save('metrics-before',fetchmetrics());print('READINESS_PASS_ACTIVATED_RULES_HEALTHY_IDLE_SENSORS_MAY_BE_ABSENT',flush=True)
