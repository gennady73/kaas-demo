import ipaddress,ssl,tempfile
PIN='d7ba0cb20220e3f9f7f8570e34a2b3725291f77b';RUNTIME='5905484708f8e2bef22cb7754dd129e85eda4d0c';NAME='kaas-r3-hhost-v1-r1'
plan=json.loads((P/'plan.disabled.json').read_text());assert JOBS==plan['protected_Jobs']+['kaas-r3-hca-v1-r1']
subprocess.run(['git','-C',str(G),'merge-base','--is-ancestor',PIN,'origin/main'],check=True)
for base in [P,B]:
 manifest=json.loads((base/'artifact-manifest.json').read_text())['files']
 for n,h in manifest.items():
  assert hashlib.sha256((base/n).read_bytes()).hexdigest()==h
  assert subprocess.check_output(['git','-C',str(G),'show',PIN+':'+str((base/n).relative_to(G))])==(base/n).read_bytes()
for n,h in plan['runtime_source_sha256'].items():
 assert hashlib.sha256((B/'source'/n).read_bytes()).hexdigest()==h
 assert subprocess.check_output(['git','-C',str(G),'show',RUNTIME+':packaging/r3-http-tls-probe/source/'+n])==(B/'source'/n).read_bytes()
resources=list(yaml.safe_load_all((P/'disabled/resources-hhost.yaml.disabled').read_text()))
for d in resources:
 assert get(d['kind'].lower(),'kaas-demo',d['metadata']['name'],optional=True)is None
ns=get('namespace',name='kaas-demo');save('namespace-before',ns)
start,size=map(int,ns['metadata']['annotations']['openshift.io/sa.scc.supplemental-groups'].split('/'));assert start<=1000770000<start+size
for resource in ['resourcequotas','limitranges']:
 d=get(resource,'kaas-demo');save(resource,d);assert not d['items']
for verb,res in [('create','serviceaccounts'),('create','configmaps'),('create','networkpolicies.networking.k8s.io'),('create','jobs.batch'),('patch','jobs.batch'),('get','pods/log'),('create','pods/exec')]:assert oc(['auth','can-i',verb,res,'-n','kaas-demo']).stdout.decode().strip()=='yes'
dep=get('deployment','kaas-demo','kaas-r2-evidence');save('sink-deployment-before',dep)
assert dep['spec']['replicas']==1 and dep['status']['observedGeneration']==dep['metadata']['generation'] and dep['status'].get('readyReplicas')==1 and dep['status'].get('availableReplicas')==1
pods=get('pods','kaas-demo')['items'];sinkpods=[p for p in pods if p['metadata'].get('labels',{}).get('kaas.example.com/r2-component')=='evidence' and not p['metadata'].get('deletionTimestamp')]
assert len(sinkpods)==1;sink=sinkpods[0];assert sink['status']['phase']=='Running'and any(c['type']=='Ready'and c['status']=='True'for c in sink['status']['conditions'])
expected_sink_image='image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-sink@sha256:f730c89baceda0f8a536ab9c94696b768c996fe55d60202300095b4d450efa25'
assert sink['spec']['containers'][0]['image']==expected_sink_image and sink['status']['containerStatuses'][0]['imageID'].endswith(expected_sink_image.split('@')[1]);save('sink-Pod-before',sink)
service=get('service','kaas-demo','kaas-r2-evidence');save('sink-Service-before',service)
assert any(x['port']==8443 and x['protocol']=='TCP'for x in service['spec']['ports']) and all(sink['metadata']['labels'].get(k)==v for k,v in service['spec']['selector'].items())
def capture_binding():
 svc=get('service','kaas-demo','kaas-r2-evidence');ss=json.loads(oc(['get','endpointslices','-n','kaas-demo','-l','kubernetes.io/service-name=kaas-r2-evidence','-o','json']).stdout)['items']
 pod=get('pod','kaas-demo',sink['metadata']['name']);assert not pod['metadata'].get('deletionTimestamp')and any(c['type']=='Ready'and c['status']=='True'for c in pod['status']['conditions'])
 candidates=[]
 for sl in ss:
  if sl.get('addressType')!='IPv4' or not any(p.get('port')==8443 and p.get('protocol','TCP')=='TCP'for p in sl.get('ports',[])):continue
  for e in sl.get('endpoints',[]):
   if e.get('conditions',{}).get('ready')is not True or e.get('conditions',{}).get('terminating')is True:continue
   tr=e.get('targetRef',{})
   if tr.get('kind')!='Pod'or tr.get('uid')!=pod['metadata']['uid']or tr.get('name')!=pod['metadata']['name']:continue
   for a in e['addresses']:
    ip=ipaddress.IPv4Address(a)
    if a!=str(ip)or not any(ip in ipaddress.IPv4Network(n)for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'])or a!=pod['status']['podIP']:continue
    candidates.append({'address':a,'namespace':'kaas-demo','pod_name':pod['metadata']['name'],'pod_uid':pod['metadata']['uid'],'service_name':'kaas-r2-evidence','service_uid':svc['metadata']['uid'],'observed_epoch':int(time.time())})
 assert len(candidates)==1
 assert all(pod['metadata']['labels'].get(k)==v for k,v in svc['spec']['selector'].items())
 return candidates[0],ss
binding,slices=capture_binding();save('sink-EndpointSlices-before',slices);save('backend-before',binding)
trust=get('configmap','kaas-demo','kaas-r2-sink-trust');save('public-trust-before',trust);ca=trust['data']['service-ca.crt'];assert ca!=(B/'source/wrong-ca.crt').read_text()
# This readonly exec reads public serving certificate and source hashes only; no private key, Secret API, HTTP or store access.
inspection="import json,hashlib;from pathlib import Path;print(json.dumps({'public_serving_certificate':Path('/tls/tls.crt').read_text(),'source_sha256':{n:hashlib.sha256((Path('/opt/r2-sink')/n).read_bytes()).hexdigest()for n in ['server.py','store.py','verify_export.py']}}))"
actual=json.loads(oc(['exec','-n','kaas-demo',sink['metadata']['name'],'-c','evidence','--','python3','-c',inspection]).stdout)
for n,h in actual['source_sha256'].items():assert hashlib.sha256((G/'tests/tenant-r2-native/sink'/n).read_bytes()).hexdigest()==h
save('public-certificate-and-source',actual);(O/'service-ca.pem').write_text(ca);(O/'sink-serving-public.pem').write_text(actual['public_serving_certificate'])
verify=subprocess.run(['openssl','verify','-purpose','sslserver','-verify_hostname','kaas-r2-evidence.kaas-demo.svc','-CAfile',str(O/'service-ca.pem'),str(O/'sink-serving-public.pem')],capture_output=True,text=True);save('certificate-offline-verification',{'exit_code':verify.returncode,'stdout':verify.stdout,'stderr':verify.stderr,'network_requests':0});assert verify.returncode==0
policies=get('networkpolicies','kaas-demo');save('networkpolicies-before',policies)
source_labels=resources[-1]['spec']['template']['metadata']['labels'];target_labels=sink['metadata']['labels'];nslabels=ns['metadata']['labels']
def matches(selector,labels):
 if not all(labels.get(k)==v for k,v in selector.get('matchLabels',{}).items()):return False
 for x in selector.get('matchExpressions',[]):
  k=x['key'];op=x['operator'];v=x.get('values',[])
  if op=='In'and labels.get(k)not in v:return False
  if op=='NotIn'and k in labels and labels[k]in v:return False
  if op=='Exists'and k not in labels:return False
  if op=='DoesNotExist'and k in labels:return False
 return True
source_egress=[p for p in policies['items']if 'Egress'in p['spec'].get('policyTypes',[])and matches(p['spec']['podSelector'],source_labels)]
assert not source_egress # new candidate must not inherit native-client or other broader egress policy
selected_ingress=[p for p in policies['items']if 'Ingress'in p['spec'].get('policyTypes',[])and matches(p['spec']['podSelector'],target_labels)]
assert selected_ingress
allow=False
for p in selected_ingress:
 for rule in p['spec'].get('ingress',[]):
  ports=rule.get('ports',[])
  if ports and not any(x.get('protocol','TCP')=='TCP'and x.get('port')==8443 for x in ports):continue
  for peer in rule.get('from',[{}]):
   if 'ipBlock'in peer:continue
   if matches(peer.get('namespaceSelector',{}),nslabels)and matches(peer.get('podSelector',{}),source_labels):allow=True
assert allow
save('policy-union-review',{'source_labels':source_labels,'existing_source_egress_policies':[p['metadata']['name']for p in source_egress],'sink_ingress_policies':[p['metadata']['name']for p in selected_ingress],'8443_ingress_admitted_by_owner_label':allow,'new_policy_only_egress':resources[-2]['spec'],'hostile_same_namespace_claim':False})
image=get('imagestreamimage','kaas-demo','kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a');save('image-presence',{'digest':image['image']['metadata']['name']});assert image['image']['metadata']['name'].endswith('41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a')
# Scheduler-request accounting, not a throughput or current utilization claim.
from decimal import Decimal
def q(x):
 x=str(x);units={'Ki':1024,'Mi':1024**2,'Gi':1024**3,'Ti':1024**4,'m':Decimal('.001'),'n':Decimal('.000000001'),'u':Decimal('.000001'),'k':1000,'M':1000000,'G':1000000000}
 for suffix in sorted(units,key=len,reverse=True):
  if x.endswith(suffix):return Decimal(x[:-len(suffix)])*units[suffix]
 return Decimal(x)
nodes=get('nodes')['items'];allpods=get('pods',None)['items'] if False else json.loads(oc(['get','pods','-A','-o','json']).stdout)['items'];capacity=[]
for node in nodes:
 if node['spec'].get('unschedulable')or not any(c['type']=='Ready'and c['status']=='True'for c in node['status']['conditions']):continue
 if any(t.get('effect')in ['NoSchedule','NoExecute']for t in node['spec'].get('taints',[])):continue
 used={'cpu':Decimal(0),'memory':Decimal(0)}
 for p in allpods:
  if p['spec'].get('nodeName')!=node['metadata']['name']or p.get('status',{}).get('phase')in ['Succeeded','Failed']:continue
  for key in used:
   normal=sum(q(c.get('resources',{}).get('requests',{}).get(key,'0'))for c in p['spec']['containers'])
   init=max([q(c.get('resources',{}).get('requests',{}).get(key,'0'))for c in p['spec'].get('initContainers',[])]+[Decimal(0)])
   used[key]+=max(normal,init)+q(p['spec'].get('overhead',{}).get(key,'0'))
 avail={key:q(node['status']['allocatable'][key])-used[key]for key in used};capacity.append({'name':node['metadata']['name'],'cpu_request_headroom':str(avail['cpu']),'memory_request_headroom_bytes':str(avail['memory']),'fits_100m_256Mi':avail['cpu']>=Decimal('.1')and avail['memory']>=256*1024**2})
assert any(x['fits_100m_256Mi']for x in capacity);save('scheduler-headroom',{'nodes':capacity,'scope':'Request-based estimate; excludes affinity/fragmentation and current usage; actual scheduling not proven. Native sidecar init accounting not included.'})
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
save('readiness',{'status':'PASS_READ_ONLY_HTTP_PREREQUISITES','at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'package_commit':PIN,'runtime_source_commit':RUNTIME,'eleven_Jobs_suspended_UID_RV_unchanged':True,'sink_one_Ready_Pod':True,'public_certificate_DNS_and_CA_verified_offline':True,'sink_source_hashes_match':True,'no_Secret_API_or_private_key_read':True,'HTTP_requests':0,'Kafka_requests':0,'backend':binding,'deletion_policy_changes':False,'new_probe_starts':0})
print('HHOST readiness passed: eleven Jobs unchanged, sink Ready/pinned, public certificate and policy/source checks pass; zero HTTP requests',flush=True)
