assert time.monotonic()-activation_start<600,'observation window exceeded'
a=get(APP);save('application-after-sync',a);print('ARGO',a['status'].get('operationState',{}).get('phase'),a['status']['sync']['status'],a['status']['health']['status'],flush=True)
sourcecm=get('/api/v1/namespaces/kaas-kafka/configmaps/kaas-dev-r3-jmx-metrics');save('source-configmap-after',sourcecm);assert hashlib.sha256(sourcecm['data']['metrics.yml'].encode()).hexdigest()==sel['rule_sha256']
newpods=get('/api/v1/namespaces/kaas-kafka/pods?labelSelector='+urllib.parse.quote('strimzi.io/name=kaas-dev-kafka',safe=''))['items'];summaries=[];aftergenerated=[]
for p in newpods:
 priorpod=next(b for b in before_pods if b['name']==p['metadata']['name']);assert p['metadata']['uid']==priorpod['uid'],'unexpected broker recreation';assert p['metadata'].get('annotations',{})==priorpod['annotations'],'broker annotation changed';assert all(c['ready'] for c in p['status']['containerStatuses']);assert [(c['name'],c['restartCount'],c['imageID']) for c in p['status']['containerStatuses']]==[(c['name'],c['restartCount'],c['imageID']) for c in priorpod['containers']],'restart or image change'
 cmname=next(v['configMap']['name'] for v in p['spec']['volumes'] if v['name']=='kafka-metrics-and-logging');gen=get('/api/v1/namespaces/kaas-kafka/configmaps/'+cmname);aftergenerated.append(gen)
 config=json.loads(gen['data']['metrics-config.json']);assert config==yaml.safe_load(sourcecm['data']['metrics.yml']),'generated config not converged'
 raw=req('/api/v1/namespaces/kaas-kafka/pods/'+p['metadata']['name']+':9404/proxy/metrics').decode();(O/(p['metadata']['name']+'-after.prom')).write_text(raw)
 filtered=[l for l in raw.splitlines() if not l.startswith('#') and (l.startswith('jmx_') or l.startswith('kafka_server_replicamanager_') or l.startswith('kafka_controller_kafkacontroller_') or l.startswith('kaas_kafka_quota_'))]
 summaries.append({'broker':p['metadata']['name'],'metrics':filtered});assert any(l.startswith('jmx_scrape_error') and float(l.split()[-1])==0 for l in filtered)
save('generated-configmaps-after',aftergenerated);save('exporter-after-summary',summaries);print(json.dumps(summaries),flush=True)
