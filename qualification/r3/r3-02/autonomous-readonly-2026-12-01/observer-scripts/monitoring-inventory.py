# Read-only inventory and metrics API query; no rule/route/email/workload changes.
for ns in ['openshift-monitoring','openshift-user-workload-monitoring']:
 pods=get('pods',ns)['items'];save('monitoring-Pods-'+ns,[{'name':p['metadata']['name'],'phase':p['status'].get('phase'),'conditions':p['status'].get('conditions',[]),'containers':[{'name':c['name'],'image':c['image']}for c in p['spec']['containers']],'containerStatuses':[{'name':c['name'],'ready':c['ready'],'restartCount':c['restartCount']}for c in p['status'].get('containerStatuses',[])]}for p in pods])
 save('monitoring-PVCs-'+ns,get('persistentvolumeclaims',ns))
prom=get('prometheuses.monitoring.coreos.com','openshift-user-workload-monitoring','user-workload');save('user-workload-Prometheus',prom)
assert prom['spec']['retention']=='24h'
store=get('thanosrulers.monitoring.coreos.com','openshift-user-workload-monitoring','user-workload');save('user-workload-ThanosRuler',store)
monitors=get('podmonitors.monitoring.coreos.com','kaas-kafka');save('Kafka-PodMonitors',monitors)
rules=get('prometheusrules.monitoring.coreos.com','kaas-kafka');save('Kafka-PrometheusRules',rules)
# Access only public ConfigMaps, service and route references; no SMTP/Alertmanager Secret read.
for ns,name in [('openshift-monitoring','cluster-monitoring-config'),('openshift-user-workload-monitoring','user-workload-monitoring-config')]:
 d=get('configmap',ns,name,optional=True)
 if d:save('monitoring-config-'+name,d)
svc=get('service','openshift-monitoring','thanos-querier');save('thanos-query-Service',svc)
route=get('route','openshift-monitoring','thanos-querier',optional=True)
if route:save('thanos-query-Route',route)
save('monitoring-inventory-conclusion',{'status':'FRESH_COLLECTION_INVENTORY_NO_RULE_OR_NOTIFICATION_CHANGE','prometheus_retention':'24h','Kafka_PodMonitors':len(monitors['items']),'Kafka_PrometheusRules':len(rules['items']),'metrics_API_query':'NEXT_READ_ONLY_STEP','live_alert_rule_evaluation':'NOT_INFERRED','SMTP_delivery':'DEFERRED_NOT_TESTED','workloads_or_config_changes':False,'Secret_API_operations':0})
print('Monitoring inventory refreshed;24h retention confirmed; no rule, notification or workload changed',flush=True)
