# First direct health reads for the two installation namespaces in this launch refresh.
obs=[]
for ns in ['kafka-operator','openshift-gitops-operator']:
 ds=get('deployments',ns)['items'];ps=get('pods',ns)['items']
 result={'namespace':ns,'deployments':[{'name':x['metadata']['name'],'uid':x['metadata']['uid'],'generation':x['metadata']['generation'],'observedGeneration':x.get('status',{}).get('observedGeneration'),'desired':x['spec'].get('replicas',1),'ready':x.get('status',{}).get('readyReplicas',0),'images':[c['image']for c in x['spec']['template']['spec']['containers']]}for x in ds],'nonterminal_Pods':[{'name':p['metadata']['name'],'uid':p['metadata']['uid'],'phase':p['status'].get('phase'),'Ready':any(c['type']=='Ready'and c['status']=='True'for c in p['status'].get('conditions',[]))}for p in ps if p['status'].get('phase')not in ['Succeeded','Failed']]}
 assert result['deployments']and all(x['generation']==x['observedGeneration']and x['desired']==x['ready']for x in result['deployments'])
 assert all(p['Ready']for p in result['nonterminal_Pods'])
 obs.append(result)
save('installation-operator-health',{'status':'STREAMS_AND_GITOPS_INSTALLATION_CONTROLLERS_READY','at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'namespaces':obs,'additional_metadata_reads':4,'tests_workloads_or_mutations':0})
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
print('Streams and GitOps installation controllers also Ready from direct first-read metadata; no changes',flush=True)
