import ipaddress
PIN='fb957648dafdb0cb7b93b32507afa81fe11ec2a8';ROLES=['positive_before','negative','positive_after'];CASE='R3-02-NET-H'
manifest=json.loads((V2/'artifact-manifest.json').read_text())['files']
assert subprocess.check_output(['git','-C',str(G),'rev-parse','origin/main']).decode().strip()==PIN
for n,h in manifest.items():
 assert hashlib.sha256((V2/n).read_bytes()).hexdigest()==h
 assert subprocess.check_output(['git','-C',str(G),'show',PIN+':packaging/r3-net-h-v2/'+n])==(V2/n).read_bytes()
for n,h in json.loads((V2/'plan.disabled.json').read_text())['runtime_source_sha256'].items():assert hashlib.sha256((B/'source'/n).read_bytes()).hexdigest()==h
bundles={role:list(yaml.safe_load_all((V2/f'disabled/resources-{role}.yaml.disabled').read_text()))for role in ROLES}
for ds in bundles.values():
 for d in ds:assert get(d['kind'].lower(),'kaas-demo',d['metadata']['name'],optional=True)is None
ns=get('namespace',name='kaas-demo');save('namespace-before',ns)
for resource in ['resourcequotas','limitranges']:
 d=get(resource,'kaas-demo');save(resource,d);assert not d['items']
for verb,res,namespace in [('create','serviceaccounts','kaas-demo'),('create','configmaps','kaas-demo'),('create','networkpolicies.networking.k8s.io','kaas-demo'),('create','jobs.batch','kaas-demo'),('patch','jobs.batch','kaas-demo'),('get','pods/log','kaas-demo'),('create','pods/exec','openshift-ovn-kubernetes')]:assert oc(['auth','can-i',verb,res,'-n',namespace]).stdout.decode().strip()=='yes'
dep=get('deployment','kaas-demo','kaas-r2-evidence');save('sink-deployment-before',dep);assert dep['spec']['replicas']==dep['status'].get('readyReplicas')==dep['status'].get('availableReplicas')==1 and dep['status']['observedGeneration']==dep['metadata']['generation']
ps=get('pods','kaas-demo')['items'];sinks=[p for p in ps if p['metadata'].get('labels',{}).get('kaas.example.com/r2-component')=='evidence'and not p['metadata'].get('deletionTimestamp')];assert len(sinks)==1;sink=sinks[0];assert any(c['type']=='Ready'and c['status']=='True'for c in sink['status']['conditions']);save('sink-Pod-before',sink)
service=get('service','kaas-demo','kaas-r2-evidence');save('sink-Service-before',service)
assert any(p['port']==8443 and p['protocol']=='TCP'for p in service['spec']['ports'])
def capture_binding():
 svc=get('service','kaas-demo','kaas-r2-evidence');pod=get('pod','kaas-demo',sink['metadata']['name']);assert not pod['metadata'].get('deletionTimestamp')and any(c['type']=='Ready'and c['status']=='True'for c in pod['status']['conditions'])
 assert all(pod['metadata']['labels'].get(k)==v for k,v in svc['spec']['selector'].items())
 ss=json.loads(oc(['get','endpointslices','-n','kaas-demo','-l','kubernetes.io/service-name=kaas-r2-evidence','-o','json']).stdout)['items'];candidates=[]
 for sl in ss:
  if sl.get('addressType')!='IPv4'or not any(p.get('port')==8443 and p.get('protocol','TCP')=='TCP'for p in sl.get('ports',[])):continue
  for e in sl.get('endpoints',[]):
   tr=e.get('targetRef',{})
   if e.get('conditions',{}).get('ready')is not True or e.get('conditions',{}).get('terminating')is True or tr.get('kind')!='Pod'or tr.get('uid')!=pod['metadata']['uid']:continue
   for a in e['addresses']:
    ip=ipaddress.IPv4Address(a)
    if str(ip)==a and a==pod['status']['podIP']and any(ip in ipaddress.IPv4Network(n)for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):candidates.append({'address':a,'port':8443,'namespace':'kaas-demo','pod_name':pod['metadata']['name'],'pod_uid':pod['metadata']['uid'],'service_uid':svc['metadata']['uid'],'observed_epoch':int(time.time())})
 assert len(candidates)==1
 return candidates[0],ss
binding,slices=capture_binding();save('target-before',binding);save('sink-EndpointSlices-before',slices)
identity=['address','port','namespace','pod_name','pod_uid','service_uid']
policies=get('networkpolicies','kaas-demo');save('networkpolicies-before',policies)
def matches(sel,labels):
 if not all(labels.get(k)==v for k,v in sel.get('matchLabels',{}).items()):return False
 for e in sel.get('matchExpressions',[]):
  k=e['key'];op=e['operator'];v=e.get('values',[])
  if op=='In'and labels.get(k)not in v:return False
  if op=='NotIn'and k in labels and labels[k]in v:return False
  if op=='Exists'and k not in labels:return False
  if op=='DoesNotExist'and k in labels:return False
 return True
# Freeze and inspect the complete actual policy set against the last verified snapshot;
# expected NET-H admission is only the existing owner/client selector on sink8443.
prior=json.loads((G/'qualification/r3/r3-02/net-k-run-2026-12-01/networkpolicies-after-kaas-demo.json').read_text())
assert {p['metadata']['name']:p['spec']for p in policies['items']}=={p['metadata']['name']:p['spec']for p in prior['items']}
ingress=[p for p in policies['items']if 'Ingress'in p['spec'].get('policyTypes',[])and matches(p['spec']['podSelector'],sink['metadata']['labels'])];assert len(ingress)==1 and ingress[0]['metadata']['name']=='kaas-r2-evidence'
expected_ingress=[{'from':[{'namespaceSelector':{'matchLabels':{'kubernetes.io/metadata.name':'kaas-demo'}},'podSelector':{'matchLabels':{'kaas.example.com/r2-component':'client'}}},{'namespaceSelector':{'matchLabels':{'kubernetes.io/metadata.name':'kaas-demo'}},'podSelector':{'matchLabels':{'kaas.example.com/r2-evidence-owner':'true'}}}],'ports':[{'protocol':'TCP','port':8443}]}];assert ingress[0]['spec']['ingress']==expected_ingress
reviews=[]
for role,ds in bundles.items():
 labels=ds[-1]['spec']['template']['metadata']['labels'];selected=[p['metadata']['name']for p in policies['items']if 'Egress'in p['spec'].get('policyTypes',[])and matches(p['spec']['podSelector'],labels)];assert not selected
 assert ds[-2]['spec']['egress']==[{'to':[{'namespaceSelector':{'matchLabels':{'kubernetes.io/metadata.name':'kaas-demo'}},'podSelector':{'matchLabels':{'kaas.example.com/r2-component':'evidence'}}}],'ports':[{'protocol':'TCP','port':8443}]}]
 assert (labels.get('kaas.example.com/r2-evidence-owner')=='true')==(role!='negative')and 'kaas.example.com/r2-component'not in labels
 reviews.append({'role':role,'source_labels':labels,'existing_source_egress_policies':selected,'new_egress_explicitly_allows_sink8443':True,'sink_ingress_expected_allow':role!='negative'})
save('policy-union-review',{'sink_policy':ingress[0]['metadata']['name'],'phase_sources':reviews,'actual_packet_enforcement':'PENDING_NOT_DERIVED_FROM_POLICY_SPEC'})
network=get('network.config.openshift.io',name='cluster');save('network-config',network);assert network['status']['networkType']=='OVNKubernetes'
netop=get('network.operator.openshift.io',name='cluster');save('network-operator',netop)
co=get('clusteroperator',name='network');save('network-clusteroperator',co);assert any(c['type']=='Available'and c['status']=='True'for c in co['status']['conditions'])and not any(c['type']=='Degraded'and c['status']=='True'for c in co['status']['conditions'])
ovnpods=get('pods','openshift-ovn-kubernetes')['items'];save('OVN-Pod-inventory',[{'name':p['metadata']['name'],'node':p['spec'].get('nodeName'),'labels':p['metadata']['labels'],'phase':p['status'].get('phase'),'containers':[{'name':c['name'],'image':c['image']}for c in p['spec']['containers']],'containerStatuses':p['status'].get('containerStatuses',[])}for p in ovnpods])
image=get('imagestreamimage','kaas-demo','kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a');save('image-presence',{'digest':image['image']['metadata']['name']});assert image['image']['metadata']['name'].endswith('41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a')
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
save('readiness-base',{'status':'PASS_READ_ONLY_BASE_PREREQUISITES_ENFORCEMENT_DISCOVERY_PENDING','at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_commit':PIN,'protected_eighteen_Jobs_unchanged_suspended':True,'sink_Ready':True,'target_pin':binding,'policy_and_CNI_review':'OVNKubernetes healthy; exact live policy specs inspected','application_requests':0,'Kafka_requests':0,'new_resources':0})
print('NET-H v2 base readiness passed: eighteen Jobs unchanged/suspended, sink Ready, exact policies and healthy OVN identified; no connections',flush=True)
