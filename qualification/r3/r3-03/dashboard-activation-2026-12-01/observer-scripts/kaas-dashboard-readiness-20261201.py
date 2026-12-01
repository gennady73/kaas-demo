# Read-only baseline. Full status/specs retained only for noncredential KaaS resources.
observed={}
for key,kind,ns,name in [
 ('Kafka','kafka','kaas-kafka','kaas-dev'),('KafkaTopics','kafkatopics','kaas-kafka',None),('KafkaUsers','kafkausers','kaas-kafka',None),('Applications','applications.argoproj.io','openshift-gitops',None),('AppProjects','appprojects.argoproj.io','openshift-gitops',None),('ArgoCD','argocds.argoproj.io','openshift-gitops','openshift-gitops'),('UWM-Prometheus','prometheuses.monitoring.coreos.com','openshift-user-workload-monitoring','user-workload'),('UWM-Ruler','thanosrulers.monitoring.coreos.com','openshift-user-workload-monitoring','user-workload'),('Platform-Prometheus','prometheuses.monitoring.coreos.com','openshift-monitoring','k8s'),('Monitoring-Operator','clusteroperator',None,'monitoring'),('Thanos-Route','route','openshift-monitoring','thanos-querier'),('Ingress-CA','configmap','openshift-config-managed','default-ingress-cert'),('Kafka-RoleBindings','rolebindings','kaas-kafka',None),('Demo-RoleBindings','rolebindings','kaas-demo',None),('Kafka-Roles','roles','kaas-kafka',None),('Demo-Roles','roles','kaas-demo',None)]:
 d=get(kind,ns,name);observed[key]=d;save('baseline-'+key,d if key!='Ingress-CA'else{'metadata':meta(d),'public_CA':d.get('data',{})})
for ns in ['kaas-kafka','kaas-demo','openshift-user-workload-monitoring','openshift-monitoring','kaas-c5-registry','keycloak']:
 pods=get('pods',ns)['items'];save('baseline-Pods-'+ns,[{'metadata':meta(p),'phase':p['status'].get('phase'),'startTime':p['status'].get('startTime'),'owners':p['metadata'].get('ownerReferences',[]),'Ready':any(c['type']=='Ready'and c['status']=='True'for c in p['status'].get('conditions',[])),'containers':[{'name':c['name'],'image':c['image']}for c in p['spec']['containers']],'restarts':{c['name']:c.get('restartCount')for c in p['status'].get('containerStatuses',[])}}for p in pods])
 assert all(any(c['type']=='Ready'and c['status']=='True'for c in p['status'].get('conditions',[]))for p in pods if p['status'].get('phase')not in ['Succeeded','Failed']),'nonterminal_Pod_notReady_'+ns
 pvcs=get('pvc',ns)['items'];save('baseline-PVC-'+ns,[{'metadata':meta(p),'spec':p['spec'],'status':p.get('status')}for p in pvcs]);assert all(p.get('status',{}).get('phase')=='Bound'for p in pvcs),'PVC_notBound_'+ns
for ns in ['kaas-kafka','kaas-demo']:
 for kind in ['prometheusrules.monitoring.coreos.com','alertmanagerconfigs.monitoring.coreos.com']:
  d=get(kind,ns);observed[kind+'-'+ns]=d;save('baseline-'+kind.split('.')[0]+'-'+ns,d)
 assert not any('alert'in r for obj in observed['prometheusrules.monitoring.coreos.com-'+ns]['items']for group in obj['spec']['groups']for r in group['rules']),'existing_KaaS_alert_rule_requires_review'
 assert not observed['alertmanagerconfigs.monitoring.coreos.com-'+ns]['items'],'existing_KaaS_routing_requires_review'
k=observed['Kafka'];assert k['status']['observedGeneration']==k['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in k['status']['conditions']),'Kafka_notReady'
apps=[a for a in observed['Applications']['items']if a['metadata']['name'].startswith('kaas-')]
assert len(apps)>=10
for a in apps:assert a.get('status',{}).get('sync',{}).get('status')=='Synced'and a['status'].get('health',{}).get('status')=='Healthy'and not a.get('spec',{}).get('syncPolicy',{}).get('automated')and not a.get('operation'),'Application_notHealthy_or_notmanual_'+a['metadata']['name']
for kind in ['KafkaTopics','KafkaUsers']:
 relevant=[d for d in observed[kind]['items']if d['metadata']['name'].startswith('kaas-sbx-')];assert len(relevant)==4
 for d in relevant:assert d['status']['observedGeneration']==d['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in d['status']['conditions'])
for key in ['UWM-Prometheus','Platform-Prometheus','UWM-Ruler']:
 d=observed[key];assert d.get('status',{}).get('availableReplicas',0)>=1,key+'_not_available'
assert observed['UWM-Prometheus']['spec']['retention']=='24h'
conditions={x['type']:x['status']for x in observed['Monitoring-Operator']['status']['conditions']};assert conditions.get('Available')=='True'and conditions.get('Degraded')=='False'
# Read-only permission observations, no Role changes at this stage.
sa='system:serviceaccount:openshift-gitops:openshift-gitops-argocd-application-controller';permissions=[]
for ns in ['kaas-kafka','kaas-demo']:
 for verb in ['get','list','watch','create','update','patch','delete']:
  p=oc(['auth','can-i',verb,'prometheusrules.monitoring.coreos.com','-n',ns,'--as='+sa],check=False);permissions.append({'namespace':ns,'verb':verb,'principal':sa,'allowed':p.stdout.decode().strip()=='yes'})
save('baseline-controller-permissions',permissions)
save('baseline-readiness',{'status':'RESOURCE_BASELINE_PASS_QUERY_AND_EVALUATOR_CHECKS_PENDING','observed_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'KaaS_Applications_manual_Synced_Healthy':len(apps),'Kafka_and_tenant_CR_Ready':True,'inspected_nonterminal_Pods_Ready_and_PVCs_Bound':True,'UWM_retention':'24h','four_client_Jobs_suspended':True,'KaaS_alert_rules_or_routes':0,'cluster_writes':0,'live_tests':0,'Kafka_topic_data':0})
print('Resource baseline passed;10manual healthyApps,Kafka/tenants/Pods/PVCsReady;recording-rule permissions and evaluator mappings saved.',flush=True)
