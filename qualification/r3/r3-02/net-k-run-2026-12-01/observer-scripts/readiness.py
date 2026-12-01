import ipaddress,importlib.util
PIN='40868097f633d2b095ae87448e5c6042f8043d26';ROLES=['positive_before','negative','positive_after'];CASE='R3-02-NET-K'
NEGNS='kaas-r3-negative-peer'
manifest=json.loads(subprocess.check_output(['git','-C',str(G),'show',PIN+':packaging/r3-network-boundary-probe/artifact-manifest.json']))['files']
for n,h in manifest.items():assert hashlib.sha256((B/n).read_bytes()).hexdigest()==h
# Pure collector corrections were validated once after NET-H; no runtime source change.
sp=importlib.util.spec_from_file_location('corrected_collector',B/'tools/validate_source_pod.py');guards=importlib.util.module_from_spec(sp);sys.dont_write_bytecode=True;sp.loader.exec_module(guards)
assert json.loads((B/'evidence/collector-fixes-2026-12-01/result.json').read_text())['status']=='PASS'
save('collector-source',{'helper_sha256':hashlib.sha256((B/'tools/validate_source_pod.py').read_bytes()).hexdigest(),'new_pure_regressions_pass':7,'older_15_tests_repeated':False,'runtime_observe_sha256':hashlib.sha256((B/'source/observe.py').read_bytes()).hexdigest()})
bundles={r:list(yaml.safe_load_all((B/f'disabled/resources-net-k-{r}.yaml.disabled').read_text()))for r in ROLES}
bootstrapraw=subprocess.check_output(['git','-C',str(G),'show',PIN+':packaging/r3-network-boundary-probe/disabled/proposed-namespace-and-image-pull.yaml.disabled']);assert bootstrapraw==(B/'disabled/proposed-namespace-and-image-pull.yaml.disabled').read_bytes();bootstrap=list(yaml.safe_load_all(bootstrapraw))
assert get('namespace',name=NEGNS,optional=True)is None
for d in bootstrap[1:]:assert get(d['kind'].lower(),d['metadata']['namespace'],d['metadata']['name'],optional=True)is None
for role,ds in bundles.items():
 if role=='negative':continue # Namespace absent; all objects necessarily absent there.
 for d in ds:assert get(d['kind'].lower(),d['metadata']['namespace'],d['metadata']['name'],optional=True)is None
ns=get('namespace',name='kaas-demo');save('namespace-kaas-demo-before',ns)
kafka=get('kafka','kaas-kafka','kaas-dev');save('Kafka-before',kafka);assert kafka['status']['observedGeneration']==kafka['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in kafka['status']['conditions'])
brokerpods=json.loads(oc(['get','pods','-n','kaas-kafka','-l','strimzi.io/name=kaas-dev-kafka','-o','json']).stdout)['items'];assert len(brokerpods)==3 and all(any(c['type']=='Ready'and c['status']=='True'for c in p['status']['conditions'])for p in brokerpods)
sink=sorted(brokerpods,key=lambda x:x['metadata']['name'])[0];targetnode=sink['spec']['nodeName'];save('target-Pod-before',sink)
service=get('service','kaas-kafka','kaas-dev-kafka-bootstrap');save('target-Service-before',service)
def capture_binding():
 svc=get('service','kaas-kafka','kaas-dev-kafka-bootstrap');pod=get('pod','kaas-kafka',sink['metadata']['name']);assert not pod['metadata'].get('deletionTimestamp')and any(c['type']=='Ready'and c['status']=='True'for c in pod['status']['conditions'])
 ss=json.loads(oc(['get','endpointslices','-n','kaas-kafka','-l','kubernetes.io/service-name=kaas-dev-kafka-bootstrap','-o','json']).stdout)['items'];found=[]
 for sl in ss:
  if sl.get('addressType')!='IPv4'or not any(p.get('port')==9093 for p in sl.get('ports',[])):continue
  for e in sl.get('endpoints',[]):
   if e.get('conditions',{}).get('ready')is not True or e.get('conditions',{}).get('terminating')is True or e.get('targetRef',{}).get('uid')!=pod['metadata']['uid']:continue
   for a in e['addresses']:
    ip=ipaddress.IPv4Address(a)
    if str(ip)==a and a==pod['status']['podIP']and any(ip in ipaddress.IPv4Network(n)for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):found.append({'address':a,'port':9093,'namespace':'kaas-kafka','pod_name':pod['metadata']['name'],'pod_uid':pod['metadata']['uid'],'service_uid':svc['metadata']['uid'],'observed_epoch':int(time.time())})
 assert len(found)==1
 return found[0],ss
binding,slices=capture_binding();identity=['address','port','namespace','pod_name','pod_uid','service_uid'];save('target-before',binding);save('target-EndpointSlices-before',slices)
policies=get('networkpolicies','kaas-demo');targetpolicies=get('networkpolicies','kaas-kafka');save('source-networkpolicies-before',policies);save('target-networkpolicies-before',targetpolicies)
for resource in ['resourcequotas','limitranges']:
 d=get(resource,'kaas-demo');save('kaas-demo-'+resource,d);assert not d['items']
network=get('network.config.openshift.io',name='cluster');assert network['status']['networkType']=='OVNKubernetes';save('network-config',network)
co=get('clusteroperator',name='network');save('network-clusteroperator',co);assert any(c['type']=='Available'and c['status']=='True'for c in co['status']['conditions'])and not any(c['type']=='Degraded'and c['status']=='True'for c in co['status']['conditions'])
ovnpods=get('pods','openshift-ovn-kubernetes')['items'];ovn=next(p for p in ovnpods if p['spec'].get('nodeName')==targetnode and any(c['name']=='nbdb'for c in p['spec']['containers']));OVNPOD=ovn['metadata']['name'];save('OVN-target-node',{'Pod':OVNPOD,'node':targetnode,'containers':ovn['spec']['containers'],'containerStatuses':ovn['status'].get('containerStatuses',[])})
for verb,res,namespace in [('create','namespaces',None),('create','roles.rbac.authorization.k8s.io','kaas-demo'),('create','rolebindings.rbac.authorization.k8s.io','kaas-demo'),('create','jobs.batch','kaas-demo'),('patch','jobs.batch','kaas-demo'),('create','pods/exec','openshift-ovn-kubernetes')]:assert oc(['auth','can-i',verb,res]+(['-n',namespace]if namespace else[])).stdout.decode().strip()=='yes'
node=get('node',name=targetnode);assert not node['spec'].get('unschedulable')and any(c['type']=='Ready'and c['status']=='True'for c in node['status']['conditions'])and not any(t.get('effect')in ['NoSchedule','NoExecute']for t in node['spec'].get('taints',[]));save('selected-worker',{'name':targetnode,'UID':node['metadata']['uid'],'allocatable':node['status']['allocatable'],'same_worker_placement':True,'maximum_concurrent_new_Pods':1,'per_Pod_requests':{'cpu':'25m','memory':'32Mi'}})
image=get('imagestreamimage','kaas-demo','kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a');save('image-presence',{'digest':image['image']['metadata']['name']})
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
save('readiness-base',{'status':'PASS_BASE_READY_NARROW_NEGATIVE_NAMESPACE_NOT_YET_CREATED','source_commit':PIN,'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'all_fifteen_Jobs_unchanged_suspended':True,'Kafka_three_Ready_brokers':True,'target_pin':binding,'NET_H_restarted':False,'application_connections':0,'Kafka_protocol_requests':0,'topic_value_bytes':0})
print('NET-K base readiness passed; all15prior Jobs unchanged; no namespace or test created yet',flush=True)
