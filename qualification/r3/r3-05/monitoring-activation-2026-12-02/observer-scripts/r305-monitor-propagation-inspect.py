save('generated-propagation-observed',gen)
print('GENERATED',gen['metadata']['name'],'rules',len(config.get('rules',[])),'expected_rules',len(yaml.safe_load(sourcecm['data']['metrics.yml'])['rules']),'keys',list(config.keys()),flush=True)
operator=get('/api/v1/namespaces/kafka-operator/pods')['items'];save('operator-pod-status',[{'name':p['metadata']['name'],'uid':p['metadata']['uid'],'status':p['status']} for p in operator])
print('ELAPSED',round(time.monotonic()-activation_start),flush=True)
