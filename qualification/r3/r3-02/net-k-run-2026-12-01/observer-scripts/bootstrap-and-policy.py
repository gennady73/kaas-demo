assert json.loads((O/'readiness-base.json').read_text())['status'].startswith('PASS_')
assert bootstrap[1]['rules']==[{'apiGroups':['image.openshift.io'],'resources':['imagestreams/layers'],'resourceNames':['kaas-r2-runner-05a3f2d'],'verbs':['get']}]
assert bootstrap[2]['subjects']==[{'kind':'ServiceAccount','name':'kaas-r3-net-k-negative-v1','namespace':NEGNS}]
assert get('namespace',name=NEGNS,optional=True)is None
(O/'negative-namespace-bootstrap.yaml').write_bytes(bootstrapraw)
for d in bootstrap:
 d['metadata'].setdefault('annotations',{})['kaas.example.com/activation']='user-2026-12-01-two-hour-independent-NET-K'
 actual=json.loads(oc(['create','-f','-','-o','json'],json.dumps(d).encode()).stdout);save('bootstrap-'+d['kind'].lower(),actual)
# Precreate only the precise source SA; later bundle registration will adopt this exact known UID.
sa=bundles['negative'][0];assert sa['kind']=='ServiceAccount'and sa['metadata']['namespace']==NEGNS and sa['automountServiceAccountToken']is False
actual=json.loads(oc(['create','-f','-','-o','json'],json.dumps(sa).encode()).stdout);NEGATIVE_SA_UID=actual['metadata']['uid'];save('negative-source-SA',{'name':actual['metadata']['name'],'namespace':NEGNS,'UID':NEGATIVE_SA_UID,'automountServiceAccountToken':actual['automountServiceAccountToken']})
for attempt in range(12):
 negative_ns=get('namespace',name=NEGNS)
 if negative_ns['status']['phase']=='Active'and 'openshift.io/sa.scc.uid-range'in negative_ns['metadata'].get('annotations',{}):break
 time.sleep(.5)
else:raise RuntimeError('namespace_allocation_not_ready')
save('negative-namespace-ready',negative_ns)
assert negative_ns['metadata']['labels']['kubernetes.io/metadata.name']==NEGNS and negative_ns['metadata']['labels']['pod-security.kubernetes.io/enforce']=='restricted'
assert not get('networkpolicies',NEGNS)['items'];save('negative-initial-networkpolicies',get('networkpolicies',NEGNS))
for resource in ['resourcequotas','limitranges']:
 x=get(resource,NEGNS);save('negative-'+resource,x);assert not x['items']
imp=['--as=system:serviceaccount:'+NEGNS+':kaas-r3-net-k-negative-v1','--as-group=system:serviceaccounts','--as-group=system:serviceaccounts:'+NEGNS,'--as-group=system:authenticated']
checks=[]
for resource,subresource,namespace,expected in [('imagestreams.image.openshift.io/kaas-r2-runner-05a3f2d','layers','kaas-demo','yes'),('imagestreams.image.openshift.io/kaas-r2-sink','layers','kaas-demo','no'),('secrets',None,'kaas-demo','no'),('secrets',None,NEGNS,'no')]:
 args=['auth','can-i','get',resource,'-n',namespace]+(['--subresource='+subresource]if subresource else[])+imp
 v=oc(args,check=False).stdout.decode().strip();checks.append({'resource':resource,'subresource':subresource,'namespace':namespace,'allowed':v=='yes','expected':expected});assert v==expected
save('negative-source-authorization',checks)
def matches(sel,labels):
 if not all(labels.get(k)==v for k,v in sel.get('matchLabels',{}).items()):return False
 for e in sel.get('matchExpressions',[]):
  k=e['key'];op=e['operator'];v=e.get('values',[])
  if op=='In'and labels.get(k)not in v:return False
  if op=='NotIn'and k in labels and labels[k]in v:return False
  if op=='Exists'and k not in labels:return False
  if op=='DoesNotExist'and k in labels:return False
 return True
selected=[p for p in targetpolicies['items']if 'Ingress'in p['spec'].get('policyTypes',[])and matches(p['spec']['podSelector'],sink['metadata']['labels'])];assert len(selected)==1 and selected[0]['metadata']['name']=='kaas-dev-network-policy-kafka'
rule=next(r for r in selected[0]['spec']['ingress']if any(p.get('port')==9093 for p in r.get('ports',[])))
assert rule['from']==[{'namespaceSelector':{'matchLabels':{'kubernetes.io/metadata.name':'kaas-kafka'}}},{'namespaceSelector':{'matchLabels':{'kubernetes.io/metadata.name':'kaas-demo'}}}]
for role,ds in bundles.items():
 source_ns=NEGNS if role=='negative'else'kaas-demo';labels=ds[-1]['spec']['template']['metadata']['labels'];existing=[] if role=='negative'else[p['metadata']['name']for p in policies['items']if 'Egress'in p['spec'].get('policyTypes',[])and matches(p['spec']['podSelector'],labels)];assert not existing
 assert ds[-2]['spec']['egress']==[{'to':[{'namespaceSelector':{'matchLabels':{'kubernetes.io/metadata.name':'kaas-kafka'}},'podSelector':{'matchLabels':{'strimzi.io/name':'kaas-dev-kafka'}}}],'ports':[{'protocol':'TCP','port':9093}]}]
 selected_ns=negative_ns if role=='negative'else ns
 allowed=any(matches(p['namespaceSelector'],selected_ns['metadata']['labels'])for p in rule['from']);assert allowed==(role!='negative')
save('policy-union-review',{'status':'STATIC_CURRENT_POLICY_EXPECTATIONS_CONFIRMED','target_ingress_policy':selected[0]['metadata']['name'],'source_egress_only':'Three new explicit9093to broker policies; no pre-existing source egress selection','negative_namespace':NEGNS,'permitted_namespace':'kaas-demo','actual_runtime_and_dataplane_join':'PENDING_NOT_IMPLIED'})
save('namespace-bootstrap-conclusion',{'status':'NARROW_NAMESPACE_AND_SINGLE_IMAGE_GET_ONLY_READY','source_commit':PIN,'new_namespace':NEGNS,'new_roles':1,'new_rolebindings':1,'new_source_SAs':1,'Secret_grants':0,'cross_namespace_single_image_pull_review':'allowed exactrunner; denied otherimage; canonical SA groups used','existing_policy_or_Job_changes':False,'Kafka_protocol_requests':0,'topic_value_bytes':0})
print('NET-K restricted negative namespace ready; exact one-image pull permission verified, no Secret grants; actual policy excludes it',flush=True)
