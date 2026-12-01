for n in range(8):
 j=get('job','kaas-demo',NAME)
 if any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[])):break
 time.sleep(2)
else:raise RuntimeError('terminal_Job_not_observed')
save('Job-controller-terminal',j)
if j['spec']['suspend']is False:oc(['patch','job',NAME,'-n','kaas-demo','--type=json','-p',json.dumps([{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'replace','path':'/spec/suspend','value':True}])])
j=get('job','kaas-demo',NAME);save('Job-suspended-final',j);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text());save('protected-jobs-after',jobs())
latest,sl=capture_binding();assert all(latest[k]==binding[k]for k in identity);save('backend-postrun',latest);save('sink-EndpointSlices-after',sl)
aftertrust=get('configmap','kaas-demo','kaas-r2-sink-trust');save('public-trust-after',aftertrust);assert aftertrust['data']['service-ca.crt']==ca
pub_after=json.loads(oc(['exec','-n','kaas-demo',sink['metadata']['name'],'-c','evidence','--','python3','-c',inspection]).stdout);assert pub_after==json.loads((O/'public-certificate-and-source.json').read_text());save('public-certificate-and-source-after',pub_after)
afterdep=get('deployment','kaas-demo','kaas-r2-evidence');save('sink-deployment-after',afterdep);assert afterdep['metadata']['generation']==dep['metadata']['generation']and afterdep['spec']==dep['spec']and afterdep['status'].get('readyReplicas')==1
# Existing NetworkPolicy specs remain unchanged; one new named policy is the only addition.
newpolicies=get('networkpolicies','kaas-demo');save('networkpolicies-after',newpolicies)
for old in policies['items']:
 now=next(p for p in newpolicies['items']if p['metadata']['uid']==old['metadata']['uid']);assert now['metadata']['resourceVersion']==old['metadata']['resourceVersion']and now['spec']==old['spec']
assert set(p['metadata']['name']for p in newpolicies['items'])==set(p['metadata']['name']for p in policies['items'])|{NAME}
conclusion=json.loads((O/'conclusion.json').read_text());conclusion.update(protected_eleven_UID_RV_unchanged=True,all_four_R2_Jobs_suspended=True,new_Job_suspended=True,backend_binding_revalidated_after=True,sink_Ready_after=True,sink_CA_certificate_and_source_unchanged=True,existing_policy_specs_RV_unchanged=True,deletion_policy_changed=False,external_notifications=False,other_probe_started=False,HCA_repeated=False);save('conclusion',conclusion)
JOBS.append(NAME);final=jobs();assert final[:11]==json.loads((O/'protected-jobs-before.json').read_text());save('all-twelve-Jobs-final',final)
save('session-closeout',{'status':'PASS_PRESERVATION','all_twelve_Jobs_suspended_active0':True,'original_eleven_UID_RV_unchanged':True,'original_four_client_Job_mutations':0,'new_probe_Job_suspended':True,'sink_binding_CA_certificate_source_deployment_unchanged':True,'existing_policy_changes':False,'deletion_policy_changes':0,'Registry_API_operations':0,'Kafka_requests':0,'Kafka_topic_value_bytes':0,'credential_headers':0,'Secret_API_reads':0,'case_attempts':1,'case_retries':0,'other_probe_attempts':0,'HCA_repeated':False,'further_cases_enabled':False})
now=datetime.datetime.now(datetime.timezone.utc);save('custody',{'exported_UTC':now.isoformat(),'retain_until_at_least_UTC':(now+datetime.timedelta(days=7)).isoformat(),'second_copy':'docs/reviews/r3-hhost-v1-r1-2026-12-01/','cleanup':'No automatic TTL/delete; preserve exported and completed Job/Pod evidence at least7days','credentials_exported':False})
print('HHOST closeout complete',conclusion['status'],'all twelve Jobs suspended; eleven prior Jobs unchanged; no other case',flush=True)
