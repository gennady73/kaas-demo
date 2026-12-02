route=get('/apis/route.openshift.io/v1/namespaces/openshift-monitoring/routes/thanos-querier');host='https://'+route['spec']['host'];assert host=='https://thanos-querier-openshift-monitoring.apps.ocp.rddgh.sandbox3088.opentlc.com'
ca=get('/api/v1/namespaces/openshift-config-managed/configmaps/default-ingress-cert');qctx=ssl.create_default_context(cafile=str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt'));qctx.load_verify_locations(cadata=ca['data']['ca-bundle.crt']);qop=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=qctx),NoRedirect())
selector='{namespace="kaas-kafka",kaas_cluster="kaas-dev",kaas_component="broker"}'
def query(label,expr):
 request=urllib.request.Request(host+'/api/v1/query?'+urllib.parse.urlencode({'query':expr}),headers={'Authorization':'Bearer '+token})
 with qop.open(request,timeout=20) as res:response=json.load(res)
 assert response['status']=='success';save('prometheus-'+label,{'query':expr,'response':response,'tls_verified':True});return response['data']['result']
up=query('up','up'+selector);age=query('up-age','time()-timestamp(up'+selector+')');assert len(up)==len(age)==3 and all(float(v['value'][1])==1 for v in up);assert all(0<=float(v['value'][1])<75 for v in age)
health=query('health','{__name__=~"kafka_server_replicamanager_.*|kafka_controller_kafkacontroller_.*",namespace="kaas-kafka",kaas_cluster="kaas-dev",kaas_component="broker"}')
assert len(health)==15
for v in health:
 assert float(v['value'][1])==(1 if v['metric']['__name__'].endswith('activecontrollercount') and float(v['value'][1])==1 else 0)
assert sum(float(v['value'][1]) for v in health if v['metric']['__name__'].endswith('activecontrollercount'))==1
quota=query('quota-series','{__name__=~"kaas_kafka_quota_.*",namespace="kaas-kafka",kaas_cluster="kaas-dev",kaas_component="broker"}')
print('PROMETHEUS_HEALTHY',len(up),'targets',len(health),'health samples','quota_samples',len(quota),flush=True)
