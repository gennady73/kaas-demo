assert json.loads((O/'conclusion.json').read_text())['status']=='PASS_SCOPED_KCA'
assert json.loads((O/'conclusion.json').read_text())['backend_revalidated_after']
KCA_OUTPUT=O
JOBS.append('kaas-r3-kca-v2-r1')
O=G/'qualification/r3/r3-02/khost-run-2026-11-30';O.mkdir(parents=True,exist_ok=True)
operations=[]
live_started=False
save('protected-jobs-before',jobs())
import ssl
PIN='ca940ed14ae2b9c2249cbfef09fe9ff7276ae191';NAME='kaas-r3-khost-v2-r1'
manifest=json.loads((B/'artifact-manifest.json').read_text())
for f,h in manifest['files'].items():
 if hashlib.sha256((B/f).read_bytes()).hexdigest()!=h:raise RuntimeError('local_package_drift')
 published=subprocess.check_output(['git','-C',str(G),'show',PIN+':packaging/r3-kafka-tls-probe/'+f])
 if published!=(B/f).read_bytes():raise RuntimeError('not_exact_requested_commit')
resources=list(yaml.safe_load_all((B/'disabled/resources-khost.yaml.disabled').read_text()))
for d in resources:
 if get(d['kind'].lower(),'kaas-demo',d['metadata']['name'],optional=True) is not None:raise RuntimeError('new_resource_collision_'+d['kind'])
k=get('kafka','kaas-kafka','kaas-dev');save('kafka-before',k)
if k['status'].get('observedGeneration')!=k['metadata']['generation'] or not any(c['type']=='Ready' and c['status']=='True' for c in k['status']['conditions']):raise RuntimeError('kafka_not_current_ready')
bs=json.loads(oc(['get','pods','-n','kaas-kafka','-l','strimzi.io/name=kaas-dev-kafka','-o','json']).stdout)['items']
save('broker-readiness',[{'name':x['metadata']['name'],'uid':x['metadata']['uid'],'labels':x['metadata']['labels'],'phase':x['status']['phase'],'conditions':x['status'].get('conditions'),'containers':[{'name':c['name'],'ready':c['ready'],'restartCount':c['restartCount']} for c in x['status'].get('containerStatuses',[])]} for x in bs])
if len(bs)!=3 or not all(any(c['type']=='Ready' and c['status']=='True' for c in p['status']['conditions']) for p in bs):raise RuntimeError('brokers_not_ready')
svc=get('service','kaas-kafka','kaas-dev-kafka-bootstrap');save('bootstrap-service',svc)
if not any(p.get('port')==9093 for p in svc['spec']['ports']):raise RuntimeError('TLS_port_missing')
es=json.loads(oc(['get','endpointslices','-n','kaas-kafka','-l','kubernetes.io/service-name=kaas-dev-kafka-bootstrap','-o','json']).stdout)['items'];save('bootstrap-endpoints',es)
ready=[e for x in es for e in x.get('endpoints',[]) if e.get('conditions',{}).get('ready') is True]
if len(ready)!=3:raise RuntimeError('ready_endpoint_count_changed')
ca=get('configmap','kaas-demo','kaas-r2-cluster-ca');client_ca=ca['data']['ca.crt'];save('CA-configmap',ca)
listener=next(x for x in k['status']['listeners'] if x['name']=='tls')
client_der=ssl.PEM_cert_to_DER_cert(client_ca)
if not any(ssl.PEM_cert_to_DER_cert(c)==client_der for c in listener['certificates']):raise RuntimeError('public_CA_delivery_mismatch')
wrong_der=ssl.PEM_cert_to_DER_cert((B/'fixtures/wrong-ca.crt').read_text())
if client_der==wrong_der:raise RuntimeError('unrelated_CA_collision')
save('CA-consistency',{'client_CA_matches_operator_listener_CA':True,'wrong_fixture_differs_from_real_CA':True,'client_CA_der_sha256':hashlib.sha256(client_der).hexdigest(),'wrong_CA_der_sha256':hashlib.sha256(wrong_der).hexdigest(),'credential_Secret_reads':0})
cert=subprocess.run(['openssl','x509','-noout','-subject','-issuer','-dates','-fingerprint','-sha256'],input=client_ca.encode(),capture_output=True,timeout=5)
if cert.returncode:raise RuntimeError('public_CA_inspection_failed')
(O/'public-CA-inspection.txt').write_bytes(cert.stdout)
for ns in ['kaas-demo','kaas-kafka']:save('networkpolicies-'+ns,get('networkpolicies',ns))
dns=json.loads(oc(['get','pods','-n','openshift-dns','-l','dns.operator.openshift.io/daemonset-dns=default','-o','json']).stdout)
save('DNS-readiness',[{'name':x['metadata']['name'],'labels':x['metadata']['labels'],'conditions':x['status'].get('conditions')} for x in dns['items']])
if not any(any(c['type']=='Ready' and c['status']=='True' for c in x['status'].get('conditions',[])) for x in dns['items']):raise RuntimeError('DNS_not_ready')
ns=get('namespace',name='kaas-demo');save('namespace',{'metadata':{f:ns['metadata'].get(f) for f in ['name','uid','labels','annotations']}})
start_range,size=map(int,ns['metadata']['annotations']['openshift.io/sa.scc.supplemental-groups'].split('/'))
group=next(d for d in resources if d['kind']=='Job')['spec']['template']['spec']['securityContext']['fsGroup']
if not start_range<=group<start_range+size:raise RuntimeError('namespace_group_drift')
for resource in ['resourcequotas','limitranges']:
 d=get(resource,'kaas-demo');save(resource,d)
 if d['items']:raise RuntimeError('resource_constraints_require_review')
image=get('imagestreamimage','kaas-demo','kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a')
save('image-presence',{'name':image.get('metadata',{}).get('name','kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a'),'uid':image.get('metadata',{}).get('uid'),'image':image['image'].get('dockerImageReference'),'digest':image['image']['metadata']['name']})
for verb,resource in [('create','serviceaccounts'),('create','configmaps'),('create','networkpolicies.networking.k8s.io'),('create','jobs.batch'),('patch','jobs.batch'),('get','pods/log')]:
 if oc(['auth','can-i',verb,resource,'-n','kaas-demo']).stdout.decode().strip()!='yes':raise RuntimeError('permission_denied_'+resource)
if jobs()!=json.loads((O/'protected-jobs-before.json').read_text()):raise RuntimeError('protected_jobs_changed')
save('readiness-gates',{'status':'PASS_READ_ONLY_PRECONDITIONS','at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_package_commit':PIN,'broker_ready_count':3,'ready_TLS_endpoints':3,'operator_CA_equals_mounted_public_CA':True,'fixture_CA_distinct':True,'no_credential_reads':True,'resource_names_available':True,'scoped_permissions':True,'four_R2_plus_AUTH_Jobs_suspended':True,'deletion_policy':'No Registry API or config changes; prior same-day false flags retained','target_in_Pod_behavior':'NOT_YET_RUN'})
session_token='';print('KHOST readiness PASS; no probe started',flush=True)
