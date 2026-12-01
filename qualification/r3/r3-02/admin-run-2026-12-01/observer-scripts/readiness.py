"""Observer stage; requires explicit memory-only session globals. Never auto-dispatched."""
import ssl,importlib.util
PIN='f34b9b50e88864db07a220a47c463e1adb51fde7';NAME='kaas-r3-admin-v1-r1'
subprocess.run(['git','-C',str(G),'merge-base','--is-ancestor',PIN,'origin/main'],check=True)
manifest=json.loads((B/'artifact-manifest.json').read_text())
for name,digest in manifest['files'].items():
 if hashlib.sha256((B/name).read_bytes()).hexdigest()!=digest:raise RuntimeError('package_drift')
 if subprocess.check_output(['git','-C',str(G),'show',PIN+':packaging/r3-kafka-authz-probe/'+name])!=(B/name).read_bytes():raise RuntimeError('source_not_published_tree')
resources=list(yaml.safe_load_all((B/'disabled/resources-admin.yaml.disabled').read_text()))
for d in resources:
 if get(d['kind'].lower(),'kaas-demo',d['metadata']['name'],optional=True) is not None:raise RuntimeError('new_name_collision')
k=get('kafka','kaas-kafka','kaas-dev');save('kafka-before',k)
if k['spec']['kafka'].get('version')!='4.2.0' or k['spec']['kafka'].get('authorization',{}).get('type')!='simple' or not any(x.get('name')=='tls' and x.get('port')==9093 and x.get('tls')is True and x.get('authentication',{}).get('type')=='scram-sha-512' for x in k['spec']['kafka'].get('listeners',[])):raise RuntimeError('frozen_broker_security_or_version_drift')
if k['status'].get('observedGeneration')!=k['metadata']['generation'] or not any(c['type']=='Ready' and c['status']=='True' for c in k['status']['conditions']):raise RuntimeError('kafka_not_ready')
bs=json.loads(oc(['get','pods','-n','kaas-kafka','-l','strimzi.io/name=kaas-dev-kafka','-o','json']).stdout)['items']
brokers=[{'name':p['metadata']['name'],'uid':p['metadata']['uid'],'labels':p['metadata']['labels'],'phase':p['status']['phase'],'conditions':p['status'].get('conditions',[])} for p in bs];save('broker-readiness',brokers)
if len(brokers)!=3 or not all(any(c['type']=='Ready' and c['status']=='True' for c in p['conditions']) for p in brokers):raise RuntimeError('broker_readiness')
service=get('service','kaas-kafka','kaas-dev-kafka-bootstrap');save('bootstrap-service',service)
slices=json.loads(oc(['get','endpointslices','-n','kaas-kafka','-l','kubernetes.io/service-name=kaas-dev-kafka-bootstrap','-o','json']).stdout)['items'];save('bootstrap-endpoints',slices)
ca=get('configmap','kaas-demo','kaas-r2-cluster-ca');save('public-CA',ca)
certs=next(x for x in k['status']['listeners'] if x['name']=='tls')['certificates'];pem=ca['data']['ca.crt']
if not any(ssl.PEM_cert_to_DER_cert(pem)==ssl.PEM_cert_to_DER_cert(c) for c in certs):raise RuntimeError('CA_delivery_drift')
for topic in ['kaas-sbx-a-events','kaas-sbx-b-events']:
 d=get('kafkatopic','kaas-kafka',topic)
 if d['spec']['topicName']!=topic or d['metadata']['labels']['strimzi.io/cluster']!='kaas-dev' or d['status'].get('observedGeneration')!=d['metadata']['generation'] or not any(c['type']=='Ready' and c['status']=='True' for c in d['status']['conditions']):raise RuntimeError('target_topic_not_current_ready')
 save('topic-'+topic,d)
u=get('kafkauser','kaas-kafka','kaas-sbx-a-producer');save('tenant-user',u)
expected=next(d for d in yaml.safe_load_all(subprocess.check_output(['git','-C',str(G),'show','3211df9:environments/sandbox-tenants/a/resources.yaml'])) if d['kind']=='KafkaUser' and d['metadata']['name']=='kaas-sbx-a-producer')
for key in ['authentication','authorization','quotas']:
 if u['spec'][key]!=expected['spec'][key]:raise RuntimeError('tenant_user_spec_drift')
if u['status'].get('observedGeneration')!=u['metadata']['generation'] or not any(c['type']=='Ready' and c['status']=='True' for c in u['status']['conditions']):raise RuntimeError('user_not_current_ready')
s=get('secret','kaas-kafka','kaas-sbx-a-producer');t=get('secret','kaas-demo','kaas-sbx-a-producer')
a=bytearray(base64.b64decode(s['data']['password'],validate=True));b=bytearray(base64.b64decode(t['data']['password'],validate=True))
if not a or len(a)>4096 or not hmac.compare_digest(a,b):raise RuntimeError('credential_delivery_drift')
if not any(x.get('kind')=='KafkaUser' and x.get('uid')==u['metadata']['uid'] for x in s['metadata'].get('ownerReferences',[])):raise RuntimeError('credential_source_owner')
save('credential-binding',{'source':{key:s['metadata'].get(key) for key in ['name','namespace','uid','resourceVersion']},'destination':{key:t['metadata'].get(key) for key in ['name','namespace','uid','resourceVersion']},'passwords_match_in_memory':True,'passwords_or_hashes_exported':False})
a[:]=b'\0'*len(a);b[:]=b'\0'*len(b);s.clear();t.clear();del a,b,s,t
for ns in ['kaas-demo','kaas-kafka']:save('networkpolicies-'+ns,get('networkpolicies',ns))
ns=get('namespace',name='kaas-demo');allocation=ns['metadata']['annotations']['openshift.io/sa.scc.supplemental-groups'];start,size=map(int,allocation.split('/'))
if not start<=1000770000<start+size:raise RuntimeError('SCC_allocation_changed')
save('namespace-allocation',{'namespace':'kaas-demo','UID':ns['metadata']['uid'],'supplemental_groups':allocation})
for resource in ['resourcequotas','limitranges']:
 d=get(resource,'kaas-demo');save(resource,d)
 if d['items']:raise RuntimeError('new_resource_constraints_require_review')
image=get('imagestreamimage','kaas-demo','kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a')
if image['image']['metadata']['name']!='sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a':raise RuntimeError('image_digest')
save('image-presence',{'digest':image['image']['metadata']['name']})
for verb,res in [('create','serviceaccounts'),('create','configmaps'),('create','networkpolicies.networking.k8s.io'),('create','jobs.batch'),('patch','jobs.batch'),('get','pods/log')]:
 if oc(['auth','can-i',verb,res,'-n','kaas-demo']).stdout.decode().strip()!='yes':raise RuntimeError('permission_gap')
contract_file=G/'packaging/r3-kafka-tls-probe/source/run_probe.py'
if subprocess.check_output(['git','-C',str(G),'show','ca940ed:packaging/r3-kafka-tls-probe/source/run_probe.py'])!=contract_file.read_bytes():raise RuntimeError('pin_helper_drift')
sys.dont_write_bytecode=True;spec=importlib.util.spec_from_file_location('published_pin_contract',contract_file);pin_contract=importlib.util.module_from_spec(spec);spec.loader.exec_module(pin_contract)
full_pin=pin_contract.select_backend(slices,brokers,int(time.time()));save('selected-backend',full_pin)
if jobs()!=json.loads((O/'protected-jobs-before.json').read_text()):raise RuntimeError('protected_jobs_changed')
save('readiness',{'status':'PASS_READ_ONLY_PRECONDITIONS','at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_commit':PIN,'known_foreign_topic_current_Ready':True,'tenant_user_matches_R1_spec':True,'credential_delivery_matches_in_memory':True,'cluster_CA_matches_operator':True,'broker_count_Ready':3,'backend_pin':full_pin,'protected_nine_jobs_suspended_unchanged':True,'producer_consumer_tests':False,'Kafka_topic_value_bytes':0,'new_probe_started':False})
session_token='';print('ADMIN base readiness passed, nine Jobs unchanged; no new probe started',flush=True)
