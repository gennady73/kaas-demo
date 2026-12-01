PIN='f5fe242bf24aa27322add7c1b04d91067cf752b8'
assert subprocess.check_output(['git','-C',str(G),'rev-parse','HEAD']).decode().strip()==PIN
save('API-version',json.loads(oc(['get','--raw','/version']).stdout))
owner= json.loads(oc(['auth','whoami','-o','json']).stdout)['status']['userInfo'];save('owner-identity',{'username':owner['username'],'groups':owner.get('groups',[]),'extra_fields_discarded':True})
NAMESPACES=['kaas-demo','kaas-kafka'];sas={};templates=[];all_roles={};all_bindings=[]
def metadata(d):return {k:d['metadata'].get(k)for k in ['name','namespace','uid','resourceVersion','generation']if k in d['metadata']}
def template(kind,name,ns,meta,spec,scope):
 refs=[]
 for v in spec.get('volumes',[]):
  if 'secret'in v:refs.append({'via':'volume','volume':v['name'],'secret_name':v['secret']['secretName'],'key_names':[i['key']for i in v['secret'].get('items',[])]})
  for x in v.get('projected',{}).get('sources',[]):
   if 'secret'in x:refs.append({'via':'projected_volume','volume':v['name'],'secret_name':x['secret']['name']})
 containers=[]
 for c in spec.get('initContainers',[])+spec.get('containers',[])+spec.get('ephemeralContainers',[]):
  for e in c.get('env',[]):
   if 'secretKeyRef'in e.get('valueFrom',{}):x=e['valueFrom']['secretKeyRef'];refs.append({'via':'env_secretKeyRef','container':c['name'],'secret_name':x['name'],'key_name':x['key']})
  for e in c.get('envFrom',[]):
   if 'secretRef'in e:refs.append({'via':'envFrom_secretRef','container':c['name'],'secret_name':e['secretRef']['name']})
  containers.append({'name':c['name'],'image':c['image'],'securityContext':c.get('securityContext',{}),'mounts':c.get('volumeMounts',[]),'literal_env_names_only':[e['name']for e in c.get('env',[])if 'value'in e]})
 return {'kind':kind,'name':name,'namespace':ns,'metadata':meta,'scope':scope,'serviceAccountName':spec.get('serviceAccountName','default'),'automountServiceAccountToken':spec.get('automountServiceAccountToken'),'labels':meta.get('labels',{}),'secret_references_only':refs,'projected_serviceaccount_token':any('serviceAccountToken'in x for v in spec.get('volumes',[])for x in v.get('projected',{}).get('sources',[])),'hostNetwork':spec.get('hostNetwork',False),'hostPID':spec.get('hostPID',False),'hostIPC':spec.get('hostIPC',False),'securityContext':spec.get('securityContext',{}),'containers':containers}
for ns in NAMESPACES:
 d=get('namespace',name=ns);save('namespace-'+ns,{'metadata':metadata(d),'labels':d['metadata'].get('labels',{}),'SCC_allocation_annotations':{k:v for k,v in d['metadata'].get('annotations',{}).items()if k.startswith('openshift.io/sa.scc.')}})
 a=get('serviceaccounts',ns)['items'];sas[ns]=a;save('serviceaccounts-'+ns,[{'metadata':metadata(x),'automountServiceAccountToken':x.get('automountServiceAccountToken'),'secret_reference_names':[s['name']for s in x.get('secrets',[])],'imagePullSecret_reference_names':[s['name']for s in x.get('imagePullSecrets',[])]}for x in a])
 bindings=get('rolebindings',ns)['items'];all_bindings.extend(bindings);save('rolebindings-'+ns,[{'metadata':metadata(x),'roleRef':x['roleRef'],'subjects':x.get('subjects',[])}for x in bindings]);roles=get('roles',ns)['items']
 for role in roles:all_roles[('Role',ns,role['metadata']['name'])]=role
 save('roles-'+ns,[{'metadata':metadata(x),'rules':x.get('rules',[])}for x in roles])
 for resource in ['jobs','deployments','statefulsets','daemonsets','cronjobs','pods']:
  for d in get(resource,ns)['items']:
   if resource=='pods':sp=d['spec'];mt={**metadata(d),'labels':d['metadata'].get('labels',{}),'SCC':d['metadata'].get('annotations',{}).get('openshift.io/scc')};scope='actual_pod'
   elif resource=='cronjobs':sp=d['spec']['jobTemplate']['spec']['template']['spec'];mt={**metadata(d),'labels':d['spec']['jobTemplate']['spec']['template']['metadata'].get('labels',{})};scope='controller_template'
   else:sp=d['spec']['template']['spec'];mt={**metadata(d),'labels':d['spec']['template']['metadata'].get('labels',{})};scope='controller_template'
   templates.append(template(d['kind'],d['metadata']['name'],ns,mt,sp,scope))
save('workload-credential-reference-inventory',templates)
# Control-plane bindings are public capability metadata, not credential access.
for ns in ['openshift-gitops','kafka-operator']:
 rb=get('rolebindings',ns)['items'];save('control-rolebindings-'+ns,[{'metadata':metadata(x),'roleRef':x['roleRef'],'subjects':x.get('subjects',[])}for x in rb])
crb=get('clusterrolebindings')['items'];save('relevant-clusterrolebindings',[{'metadata':metadata(x),'roleRef':x['roleRef'],'subjects':x.get('subjects',[])}for x in crb if any((s.get('kind')=='ServiceAccount'and s.get('namespace')in NAMESPACES+['openshift-gitops','kafka-operator'])or(s.get('kind')=='Group'and(s.get('name')in owner.get('groups',[])or s.get('name','').startswith('system:serviceaccounts')))or(s.get('kind')=='User'and s.get('name')==owner['username'])for s in x.get('subjects',[]))])
clusterroles=get('clusterroles')['items'];allcr={x['metadata']['name']:x for x in clusterroles};needed={x['roleRef']['name']for x in all_bindings+crb if x['roleRef']['kind']=='ClusterRole'}
save('referenced-clusterrole-rules',[{'metadata':metadata(allcr[n]),'rules':allcr[n].get('rules',[]),'aggregationRule':allcr[n].get('aggregationRule')}for n in sorted(needed)if n in allcr])
for resource in ['validatingadmissionpolicies.admissionregistration.k8s.io','validatingadmissionpolicybindings.admissionregistration.k8s.io']:
 d=get(resource);save(resource.split('.')[0],[{'metadata':metadata(x),'spec':x.get('spec',{})}for x in d['items']])
for resource in ['validatingwebhookconfigurations','mutatingwebhookconfigurations']:
 d=get(resource);save(resource,[{'metadata':metadata(x),'webhooks':[{'name':w['name'],'rules':w.get('rules',[]),'namespaceSelector':w.get('namespaceSelector'),'objectSelector':w.get('objectSelector'),'matchConditions':w.get('matchConditions'),'failurePolicy':w.get('failurePolicy'),'sideEffects':w.get('sideEffects'),'service_reference':w.get('clientConfig',{}).get('service'),'external_URL_present':'url'in w.get('clientConfig',{})}for w in x.get('webhooks',[])]}for x in d['items']])
scc=get('securitycontextconstraints.security.openshift.io')['items'];save('SCC-policy-inventory',[{'metadata':metadata(x),**{k:x.get(k)for k in ['allowPrivilegedContainer','allowHostNetwork','allowHostPID','allowHostIPC','allowHostDirVolumePlugin','volumes','runAsUser','seLinuxContext','fsGroup','supplementalGroups','users','groups','allowedCapabilities','requiredDropCapabilities']}}for x in scc])
# Actual runtime subjects only; neither is relabelled as a tenant principal.
harness=next(x for x in sas['kaas-demo']if x['metadata']['name']=='kaas-r2-harness')
sinktemplate=next(x for x in templates if x['kind']=='Deployment'and x['namespace']=='kaas-demo'and x['name']=='kaas-r2-evidence')
sinksa=next(x for x in sas['kaas-demo']if x['metadata']['name']==sinktemplate['serviceAccountName'])
subjects=[{'role':'trusted_operator_client_harness','namespace':'kaas-demo','SA_name':harness['metadata']['name'],'SA_UID':harness['metadata']['uid']},{'role':'evidence_sink_workload','namespace':'kaas-demo','SA_name':sinksa['metadata']['name'],'SA_UID':sinksa['metadata']['uid']}]
assert len({x['SA_name']for x in subjects})==2;save('actual-reviewed-subjects',subjects)
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
save('inventory-conclusion',{'status':'READ_ONLY_PUBLIC_METADATA_INVENTORY_COMPLETE','actual_subjects':subjects,'tenant_Kafka_principals_are_not_Kubernetes_SAs':True,'Secret_API_calls':0,'Secret_contents_saved':False,'workloads_or_tokens_created':0,'protected21Jobs_unchanged_suspended':True,'next':'Review exact actual subject capabilities, including named-resource grants and workload/SCC escalation; no hostile isolation claim from absence of tenant mapping.'})
print('Credential/workload public-metadata inventory complete,21Jobs unchanged; actual harness/sink principals selected, no Secret API',flush=True)
