assert started_roles==['positive_before']
newjobs=[]
for role,r in registrations.items():
 j=get('job','kaas-demo',r['name']);save('Job-final-'+role,j);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
 ps=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+r['name'],'-o','json']).stdout)['items'];save('Pods-final-'+role,ps);assert not ps
 newjobs.append(r['name'])
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text());save('protected-jobs-after',jobs())
latest,_=capture_binding();assert all(latest[k]==binding[k]for k in identity);save('target-after',latest)
after=get('deployment','kaas-demo','kaas-r2-evidence');save('sink-deployment-after',after);assert after['spec']==dep['spec']and after['metadata']['generation']==dep['metadata']['generation']and after['status'].get('readyReplicas')==1
pn=get('networkpolicies','kaas-demo');save('networkpolicies-after',pn)
for old in policies['items']:
 n=next(p for p in pn['items']if p['metadata']['uid']==old['metadata']['uid']);assert n['metadata']['resourceVersion']==old['metadata']['resourceVersion']and n['spec']==old['spec']
assert set(p['metadata']['name']for p in pn['items'])==set(p['metadata']['name']for p in policies['items'])|set(newjobs)
JOBS.extend(newjobs);save('all-fifteen-Jobs-final',jobs())
save('conclusion',{'status':'INCONCLUSIVE_COLLECTOR_STOP_NO_CANONICAL_CONTROL_RESULT','case':CASE,'source_commit':PIN,'started_roles':started_roles,'phase_Job_start_attempts':1,'case_sequence_attempts':1,'automatic_retries':0,'positive_before':'New Job was stopped by collector; canonical observer result not recovered','negative':'NOT_STARTED','positive_after':'NOT_STARTED','findings':['NET-H-COLLECTOR-01_OVSDB_SINGLETON_ENCODING_RESOLVED_BEFORE_START','NET-H-COLLECTOR-02_OMITTED_FALSE_API_FIELD'],'known_mutation':'Only new positive-before Job was unsuspended once then suspended after collector KeyError; Job controller removed its active Pod','explicit_delete_commands':0,'deletion_policy_changed':False,'old_twelve_UID_RV_unchanged':True,'all_four_client_Jobs_suspended':True,'all_fifteen_Jobs_suspended_active0':True,'sink_Ready_binding_and_deployment_unchanged':True,'existing_policy_specs_and_RV_unchanged':True,'application_write_calls_contract':0,'Kafka_requests_contract':0,'HTTP_requests_contract':0,'actual_network_connects':'NOT_RECONCILED_NO_CANONICAL_RESULT','qualification':'NOT_ESTABLISHED','further_execution_enabled':False,'collector_source_correction':'New pure metadata/OVSDB helpers,7new regression cases pass; prior15observer checks not repeated','NET_H_restarted':False})
now=datetime.datetime.now(datetime.timezone.utc);save('custody',{'exported_UTC':now.isoformat(),'retain_until_at_least_UTC':(now+datetime.timedelta(days=7)).isoformat(),'second_copy':'docs/reviews/r3-net-h-inconclusive-2026-12-01/','automatic_deletion':False,'credentials_exported':False})
save('session-closeout',{'status':'PASS_PRESERVATION_NOT_NETWORK_QUALIFICATION','all_fifteen_Jobs_suspended_active0':True,'original_twelve_UID_RV_unchanged':True,'client_Job_mutations':0,'explicit_delete_commands':0,'Secret_API_operations':0,'case_sequence_attempts':1,'negative_and_after_started':False,'next_case_enabled':False})
print('NET-H inconclusive closeout: no retry, all15Jobs suspended; original12unchanged; sinkReady',flush=True)
