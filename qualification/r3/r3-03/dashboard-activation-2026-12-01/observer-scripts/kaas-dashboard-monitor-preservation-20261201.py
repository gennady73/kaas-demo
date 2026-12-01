observations=[]
for ns in ['openshift-user-workload-monitoring','openshift-monitoring']:
 before=json.loads((O/('baseline-Pods-'+ns+'.json')).read_text());after=get('pods',ns)['items'];b={x['metadata']['uid']:x for x in before};a={p['metadata']['uid']:p for p in after};changed=set(b)!=set(a)
 detail={'namespace':ns,'Pod_UID_set_unchanged':not changed,'Pod_count_before':len(b),'Pod_count_after':len(a),'all_current_nonterminal_Ready':all(any(c['type']=='Ready'and c['status']=='True'for c in p['status'].get('conditions',[]))for p in after if p['status'].get('phase')not in ['Succeeded','Failed'])}
 detail['restarts_unchanged']=all({c['name']:c.get('restartCount')for c in a[uid]['status'].get('containerStatuses',[])}==b[uid]['restarts']for uid in set(a)&set(b));observations.append(detail);assert detail['all_current_nonterminal_Ready'],'monitoring_Pod_notReady_after'
 pvcs=get('pvc',ns)['items'];baseline=json.loads((O/('baseline-PVC-'+ns+'.json')).read_text());assert {p['metadata']['uid']for p in pvcs}=={p['metadata']['uid']for p in baseline}and all(p['status']['phase']=='Bound'for p in pvcs),'monitoring_PVC_identity_or_binding_changed'
save('monitoring-Pod-PVC-preservation',observations)
result=json.loads((O/'result.json').read_text());result['monitoring_Pod_UIDs_and_restarts_unchanged']=all(x['Pod_UID_set_unchanged']and x['restarts_unchanged']for x in observations);result['monitoring_PVCs_unchanged_Bound']=True;result['new_Pods_or_PVCs']='No additional Pod/PVC resources requested;monitoring UIDobservations separately retained'if not result['monitoring_Pod_UIDs_and_restarts_unchanged']else 0;save('result',result)
print('MonitoringPods/PVCsReady,claimsunchanged;Podidentityobservations',observations,flush=True)
