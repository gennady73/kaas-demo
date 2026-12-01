PIN='6762185491631e83d4728572e9764804e59b9624'
assert subprocess.check_output(['git','-C',str(G),'rev-parse','HEAD']).decode().strip()==PIN
NAMESPACES=['kaas-kafka','kaas-c5-registry','keycloak','openshift-gitops','openshift-user-workload-monitoring','kaas-demo']
def meta(d):return {k:d['metadata'].get(k)for k in ['name','namespace','uid','resourceVersion','generation']if k in d['metadata']}
workloads=[];pods=[];pvcs=[];routes=[]
for ns in NAMESPACES:
 for res in ['deployments','statefulsets']:
  for x in get(res,ns)['items']:
   workloads.append({'kind':x['kind'],'metadata':meta(x),'desired':x['spec'].get('replicas',1),'ready':x.get('status',{}).get('readyReplicas',0),'available':x.get('status',{}).get('availableReplicas'),'observedGeneration':x.get('status',{}).get('observedGeneration'),'conditions':x.get('status',{}).get('conditions',[]),'images':[c['image']for c in x['spec']['template']['spec']['containers']]})
 for p in get('pods',ns)['items']:
  pods.append({'metadata':meta(p),'labels':p['metadata'].get('labels',{}),'phase':p['status'].get('phase'),'deleting':bool(p['metadata'].get('deletionTimestamp')),'Ready':any(c['type']=='Ready'and c['status']=='True'for c in p['status'].get('conditions',[])),'node':p['spec'].get('nodeName'),'containers':[{'name':c['name'],'ready':c.get('ready'),'restartCount':c.get('restartCount'),'imageID':c.get('imageID'),'state_types':list(c.get('state',{}))}for c in p['status'].get('containerStatuses',[])]})
 for p in get('persistentvolumeclaims',ns)['items']:pvcs.append({'metadata':meta(p),'phase':p['status'].get('phase'),'storageClass':p['spec'].get('storageClassName'),'requested':p['spec']['resources']['requests'].get('storage'),'capacity':p['status'].get('capacity',{}).get('storage'),'accessModes':p['spec'].get('accessModes')})
 if ns in ['kaas-c5-registry','keycloak','openshift-gitops']:
  for d in get('routes.route.openshift.io',ns)['items']:routes.append({'metadata':meta(d),'host':d['spec']['host'],'service':d['spec']['to'],'tls_termination':d['spec'].get('tls',{}).get('termination'),'status_ingress':d.get('status',{}).get('ingress',[])})
save('workload-health',workloads);save('Pod-health',pods);save('PVC-health',pvcs);save('Routes',routes)
k=get('kafka','kaas-kafka','kaas-dev');save('Kafka-health',{'metadata':meta(k),'status':k.get('status',{}),'version':k['spec']['kafka'].get('version'),'metadataVersion':k['spec']['kafka'].get('metadataVersion'),'cruiseControl_configured':'cruiseControl'in k['spec'],'listeners':k['spec']['kafka']['listeners'],'config':{x:v for x,v in k['spec']['kafka'].get('config',{}).items()if x in ['default.replication.factor','min.insync.replicas','auto.create.topics.enable','message.max.bytes','replica.fetch.max.bytes','log.retention.hours','log.retention.ms']}})
kr=get('apicurioregistries3.registry.apicur.io','kaas-c5-registry','kaas-c5-registry');save('Registry-health',{'metadata':meta(kr),'status':kr.get('status',{})})
for res,out in [('keycloaks.k8s.keycloak.org','Keycloak-health'),('keycloakrealmimports.k8s.keycloak.org','Keycloak-RealmImports')]:
 d=get(res,'keycloak');save(out,[{'metadata':meta(x),'status':x.get('status',{})}for x in d['items']])
ac=get('argocds.argoproj.io','openshift-gitops','openshift-gitops');save('ArgoCD-health',{'metadata':meta(ac),'status':ac.get('status',{})})
apps=get('applications.argoproj.io','openshift-gitops')['items'];kaasapps=[]
for a in apps:
 if not a['metadata']['name'].startswith('kaas-'):continue
 auto=a['spec'].get('syncPolicy',{}).get('automated');auto_effective=auto is not None and auto.get('enabled',True)is not False
 kaasapps.append({'metadata':meta(a),'project':a['spec']['project'],'source':a['spec'].get('source'),'destination':a['spec'].get('destination'),'auto_sync_effective':auto_effective,'sync':a.get('status',{}).get('sync',{}),'health':a.get('status',{}).get('health',{}),'conditions':a.get('status',{}).get('conditions',[])})
save('KaaS-Applications',kaasapps)
for res in ['kafkatopics','kafkausers']:
 selected=[]
 for x in get(res+'.kafka.strimzi.io','kaas-kafka')['items']:
  if not x['metadata']['name'].startswith('kaas-sbx-'):continue
  selected.append({'metadata':meta(x),'spec':x['spec'],'status':x.get('status',{})})
 save('Tenant-'+res,selected)
operators=[]
for ns in ['kafka-operator','openshift-gitops-operator','kaas-c5-registry']:
 for x in get('clusterserviceversions.operators.coreos.com',ns)['items']:
  operators.append({'metadata':meta(x),'version':x['spec'].get('version'),'phase':x.get('status',{}).get('phase'),'reason':x.get('status',{}).get('reason')})
save('Operator-versions',operators)
uwm=get('prometheus.monitoring.coreos.com','openshift-user-workload-monitoring');save('Monitoring-retention',[{'metadata':meta(x),'retention':x['spec'].get('retention'),'replicas':x['spec'].get('replicas'),'status':x.get('status',{})}for x in uwm['items']])
# Current PodMonitor/rule inventory only, no query/probe/notification or rule activation.
for res in ['podmonitors.monitoring.coreos.com','prometheusrules.monitoring.coreos.com']:
 d=get(res,'kaas-kafka');save('Monitoring-'+res.split('.')[0],[{'metadata':meta(x),'spec':x['spec']}for x in d['items']])
# Read public ingress CA for certificate-verified owner browser URLs, no Secret request.
public=get('configmap','openshift-config-managed','default-ingress-cert');save('public-ingress-CA',{'metadata':meta(public),'data':public.get('data',{})})
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
save('inventory-closeout',{'status':'READ_ONLY_LAUNCH_INVENTORY_COMPLETE','at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_commit':PIN,'all21namedJobs_unchanged_suspended':True,'Secret_API_calls':0,'workloads_created_or_started':0,'Kafka_protocol_requests':0,'topic_values':0,'resource_mutations':0,'auto_sync_effective_values':[a['auto_sync_effective']for a in kaasapps]})
print('Read-only launch inventory complete:',len(kaasapps),'KaaSApps;',len(workloads),'controllers;',len(pvcs),'PVCs;21Jobs unchanged',flush=True)
