P=G/'packaging/r3-quota-metrics/activation';sel=json.loads((P/'selection.disabled.json').read_text());old=json.loads((P/'source-snapshots/owning-application.observed.json').read_text());a=get(APP)
assert a['metadata']['uid']==old['metadata']['uid'];assert a['spec']==old['spec'],'Application spec drift';assert not a.get('operation');assert a['status']['sync']['status']=='Synced' and a['status']['health']['status']=='Healthy'
save('application-before',a)
k=get('/apis/kafka.strimzi.io/v1/namespaces/kaas-kafka/kafkas/kaas-dev');assert any(c['type']=='Ready' and c['status']=='True' for c in k['status']['conditions']);assert k['status']['observedGeneration']==k['metadata']['generation'];save('kafka-before',k)
cm=get('/api/v1/namespaces/kaas-kafka/configmaps/kaas-dev-r3-jmx-metrics');assert cm['metadata']['uid']=='a7abfe2d-ece7-42ac-9e0b-66393912813e';assert hashlib.sha256(cm['data']['metrics.yml'].encode()).hexdigest()==sel['rollback_rule_sha256'];save('source-configmap-before',cm)
pm=get('/apis/monitoring.coreos.com/v1/namespaces/kaas-kafka/podmonitors/kaas-dev-broker-metrics');expected=yaml.safe_load((P/'source-snapshots/baseline/podmonitor.yaml.disabled').read_text());pmcrd=get('/apis/apiextensions.k8s.io/v1/customresourcedefinitions/podmonitors.monitoring.coreos.com'); pmver=next(v for v in pmcrd['spec']['versions'] if v['name']=='v1'); action_schema=pmver['schema']['openAPIV3Schema']['properties']['spec']['properties']['podMetricsEndpoints']['items']['properties']['relabelings']['items']['properties']['action']; assert action_schema['default']=='replace'; save('podmonitor-action-default',action_schema)
for endpoint in expected['spec']['podMetricsEndpoints']:
 for rule in endpoint.get('relabelings',[]):rule.setdefault('action','replace')
assert pm['spec']==expected['spec'],'PodMonitor differs beyond installed CRD default';save('podmonitor-before',pm)
prior=json.loads((R/'docs/reviews/r3-05-quota-metrics-preparation-2026-12-02/installed-metadata.json').read_text());pods=get('/api/v1/namespaces/kaas-kafka/pods?labelSelector='+urllib.parse.quote('strimzi.io/name=kaas-dev-kafka',safe=''))['items'];assert len(pods)==3
before_pods=[];generated=[]
for p in pods:
 assert all(c['ready'] for c in p['status']['containerStatuses'])
 ref=next(q for q in prior['broker_pods'] if q['name']==p['metadata']['name']);assert [c['imageID'] for c in p['status']['containerStatuses']]==[c['imageID'] for c in ref['images']]
 before_pods.append({'name':p['metadata']['name'],'uid':p['metadata']['uid'],'annotations':p['metadata'].get('annotations',{}),'containers':p['status']['containerStatuses']})
 cmname=next(v['configMap']['name'] for v in p['spec']['volumes'] if v['name']=='kafka-metrics-and-logging');generated.append(get('/api/v1/namespaces/kaas-kafka/configmaps/'+cmname))
 text=req('/api/v1/namespaces/kaas-kafka/pods/'+p['metadata']['name']+':9404/proxy/metrics').decode();(O/(p['metadata']['name']+'-before.prom')).write_text(text)
 samples=[line for line in text.splitlines() if not line.startswith('#')]
 assert any(line.startswith('jmx_scrape_error') and float(line.split()[-1])==0 for line in samples),'scrape error'
 for family in ['kafka_server_replicamanager_underreplicatedpartitions','kafka_server_replicamanager_underminisrpartitioncount','kafka_server_replicamanager_offlinereplicacount','kafka_controller_kafkacontroller_offlinepartitionscount']:
  matches=[line for line in samples if line.startswith(family+' ') or line.startswith(family+'{')];assert matches and all(float(line.split()[-1])==0 for line in matches),family
save('brokers-before',before_pods);save('generated-configmaps-before',generated)
crd=get('/apis/apiextensions.k8s.io/v1/customresourcedefinitions/applications.argoproj.io');ver=next(v for v in crd['spec']['versions'] if v['name']=='v1alpha1');props=ver['schema']['openAPIV3Schema']['properties']['spec']['properties']['source']['properties']['kustomize']['properties'];assert 'patches' in props;save('installed-inline-patch-schema',props['patches'])
print('READINESS_PASS',len(pods),'brokers',flush=True)
