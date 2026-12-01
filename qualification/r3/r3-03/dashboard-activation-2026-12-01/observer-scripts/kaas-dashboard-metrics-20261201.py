assert json.loads((O/'baseline-readiness.json').read_text())['status']=='RESOURCE_BASELINE_PASS_QUERY_AND_EVALUATOR_CHECKS_PENDING'
ca=observed['Ingress-CA']['data']['ca-bundle.crt'];ctx=ssl.create_default_context(cafile=str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt'));ctx.load_verify_locations(cadata=ca)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx),NoRedirect())
HOST='https://'+observed['Thanos-Route']['spec']['host'];assert HOST=='https://thanos-querier-openshift-monitoring.apps.ocp.rddgh.sandbox3088.opentlc.com'
selector='{namespace="kaas-kafka",kaas_cluster="kaas-dev",kaas_component="broker"}'
families=['kafka_server_replicamanager_offlinereplicacount','kafka_controller_kafkacontroller_offlinepartitionscount','kafka_server_replicamanager_underminisrpartitioncount','kafka_server_replicamanager_underreplicatedpartitions','kafka_controller_kafkacontroller_activecontrollercount']
def http_get(url):
 assert url.startswith(HOST+'/api/')
 request=urllib.request.Request(url,headers={'Authorization':'Bearer '+session_token})
 with opener.open(request,timeout=15)as response:raw=response.read(2097153);assert response.status==200 and len(raw)<=2097152
 return json.loads(raw)
def query(name,expr):
 data=http_get(HOST+'/api/v1/query?'+urllib.parse.urlencode({'query':expr}));assert data['status']=='success'
 save('query-'+name,{'query':expr,'response':data,'CA_verified':True,'read_only':True});return data['data']['result']
up=query('up','up'+selector);fresh=query('up-age','time() - timestamp(up'+selector+')');assert len(up)==len(fresh)==3 and all(float(s['value'][1])==1 for s in up)and all(0<=float(s['value'][1])<=75 for s in fresh)
gauges=query('five-families','{__name__=~"'+'|'.join(families)+'",namespace="kaas-kafka",kaas_cluster="kaas-dev",kaas_component="broker"}')
for family in families:
 values=[float(s['value'][1])for s in gauges if s['metric']['__name__']==family];assert len(values)==3,'family_count_'+family
 assert sum(values)==(1 if family==families[-1]else 0),'unhealthy_gauge_'+family
collisions=query('recording-collisions','{__name__=~"kaas:(broker_scrape_problem|broker_family_missing|broker_under_min_isr|broker_under_replicated|broker_offline_partitions|broker_active_controllers|evidence_available_bytes|evidence_replicas_available|evidence_series_missing)"}');assert not collisions,'recording_name_collision'
space=query('evidence-space','kubelet_volume_stats_available_bytes{namespace="kaas-demo",persistentvolumeclaim="kaas-r2-native-evidence"}')
replicas=query('evidence-replicas','kube_deployment_status_replicas_available{namespace="kaas-demo",deployment="kaas-r2-evidence"}')
assert space and all(float(s['value'][1])>134217728 for s in space),'evidence_space_missing_or_low'
assert replicas and all(float(s['value'][1])>=1 for s in replicas),'evidence_deployment_unavailable'
ns_labels={}
for ns in ['kaas-kafka','kaas-demo']:
 d=get('namespace',None,ns);labels=d['metadata'].get('labels',{});ns_labels[ns]={'metadata':meta(d),'labels':labels};assert labels.get('openshift.io/cluster-monitoring')!='true'and labels.get('openshift.io/user-monitoring')!='false','namespace_excluded_from_UWM'
save('namespace-selector-check',ns_labels)
save('metrics-readiness',{'status':'RAW_QUERY_INPUTS_HEALTHY_AND_COLLISION_FREE','three_broker_targets_fresh_up':True,'five_families_15gauges_healthy':True,'recording_collisions':0,'evidence_source_series_present_in_cluster_Thanos':True,'evidence_available_bytes':[float(s['value'][1])for s in space],'evidence_replicas':[float(s['value'][1])for s in replicas],'actual_evaluation_plane':'UWM ThanosRuler selects both namespaces;enforcednamespace=source namespace;query-config endpoint provenance still to confirm','queries_are_readiness_not_synthetic_tests':True,'Kafka_data':0,'writes':0})
print('Metrics readiness passed:3fresh broker targets,15healthy gauges,no recordnamecollision,evidencePVC/deployment seriesavailable;UWMnamespace selectors match.',flush=True)
