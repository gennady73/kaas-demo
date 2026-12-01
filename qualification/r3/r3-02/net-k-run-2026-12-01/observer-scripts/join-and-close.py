assert started_roles==ROLES and len(phase_summaries)==3 and all(s['observation_acceptable_to_continue']for s in phase_summaries)
assert [s['transport_outcome']for s in phase_summaries]==['CONNECTED','TIMEOUT','CONNECTED']
# Join actual denied observation to the intended installed ingress layer; do not promote timeout alone.
negative=(O/'OVN-trace-negative.txt').read_text();physical=(O/'OVS-ofproto-trace-negative.txt').read_text();after=(O/'OVS-ofproto-trace-positive_after.txt').read_text();neg_input=json.loads((O/'trace-input-negative.json').read_text());phys_input=json.loads((O/'OVS-trace-input-negative.json').read_text())
assert neg_input['OVN_trace_exit']==0 and phys_input['exit_code']==0
assert 'ls_in_acl_after_lb_eval'in negative and 'tcp.dst==9093'in negative and 'priority 2001'in negative
assert 'outport = "kaas-kafka_'+sink['metadata']['name']+'"'in negative
assert 'ls_out_acl_eval'in negative and 'reg0[9] == 1'in negative and 'priority 2000, uuid e07eefdd'in negative
assert physical.rstrip().endswith('Datapath actions: drop')and 'cookie 0xe07eefdd'in physical and 'cookie 0xf05dc270'in physical
assert 'output:10'in after and not after.rstrip().endswith('Datapath actions: drop')
# Resolve the actual logical-flow and underlying NB default-deny ACL relationship.
r=ovnexec('nbdb',['ovn-sbctl','--db=unix:/var/run/ovn/ovnsb_db.sock','--timeout=4','--format=json','--columns=_uuid,external_ids,pipeline,table_id,match,actions','list','Logical_Flow','e07eefdd'],check=False)
save('denied-SB-logical-flow-query',{'exit_code':r.returncode,'stdout':r.stdout.decode(),'stderr':r.stderr.decode()});assert r.returncode==0
sb=json.loads(r.stdout);rows=[dict(zip(sb['headings'],row))for row in sb['data']];save('denied-SB-logical-flow',rows);assert len(rows)==1 and rows[0]['pipeline']=='egress'and 'outport'in rows[0]['match']
nbdeny=next(a for a in selectedacls if a['name']=='NP:kaas-kafka:Ingress'and a['action']=='drop');hint=dict(rows[0]['external_ids'][1]).get('stage-hint');assert hint==nbdeny['_uuid'][1]
save('enforcement-join',{'status':'PASS_SCOPED_NET_K_CORROBORATED','negative_actual_transport':'TIMEOUT','positive_before_and_after_actual_transport':'CONNECTED','negative_source_Pod_UID':neg_input['source_Pod_UID'],'negative_source_IP':neg_input['source_IP'],'target_Pod_UID':binding['pod_uid'],'target_IP':binding['address'],'same_worker':targetnode,'source_egress':'Explicit installed NET-K egress allow rule matches9093 in ls_in_acl_after_lb_eval priority2001','target_ingress':'Installed SB ls_out_acl_eval default deny rule e07eefdd matched target outport; maps bystage-hint to NB namespace ingress drop ACL','NB_default_deny_ACL_UUID':nbdeny['_uuid'][1],'SB_logical_flow_UUID':rows[0]['_uuid'][1],'OpenFlow_rule_cookie':'e07eefdd','negative_physical_replay_final_action':'drop','positive_after_physical_replay':'output to target port10','simulation_scope':'Read-only installed OVN/OpenFlow replay of representative SYN using actual Pod IP/MAC/ofport/target; no packet or --generate supplied. Representative source TCP45000 is not actual ephemeral port; not packet capture or hit-count attribution.','first_positive_trace':'Initial collector trace had one ct-zone assumption/option-format issue; excluded from join, actual CONNECTED retained without rerun','runtime_probe_retries':0,'timeout_alone_used_as_PASS':False})
latest,_=capture_binding();assert all(latest[k]==binding[k]for k in identity);save('target-after',latest)
kafter=get('kafka','kaas-kafka','kaas-dev');save('Kafka-after',kafter);assert kafter['spec']==kafka['spec']and kafter['metadata']['generation']==kafka['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in kafter['status']['conditions'])
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text());save('protected-jobs-after',jobs())
for namespace,before in [('kaas-demo',policies),('kaas-kafka',targetpolicies)]:
 current=get('networkpolicies',namespace);save('networkpolicies-after-'+namespace,current)
 for old in before['items']:
  p=next(p for p in current['items']if p['metadata']['uid']==old['metadata']['uid']);assert p['metadata']['resourceVersion']==old['metadata']['resourceVersion']and p['spec']==old['spec']
manual_final=[]
for role,r in registrations.items():
 j=get('job',r['namespace'],r['name']);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0;manual_final.append({'role':role,'name':r['name'],'namespace':r['namespace'],'UID':j['metadata']['uid'],'resourceVersion':j['metadata']['resourceVersion'],'suspend':True,'active':0});save('Job-final-'+role,j)
save('new-three-Jobs-final',manual_final)
# Extend the exact final protected snapshot to include the one cross-namespace Job.
JOB_NAMESPACES={r['name']:r['namespace']for r in registrations.values()}
def jobs():
 result=[]
 for name in JOBS:
  d=get('job',JOB_NAMESPACES.get(name,'kaas-demo'),name);x={'name':name,'uid':d['metadata']['uid'],'resourceVersion':d['metadata']['resourceVersion'],'suspend':d['spec'].get('suspend'),'active':d.get('status',{}).get('active',0)}
  assert x['suspend']is True and x['active']==0;result.append(x)
 return result
JOBS.extend(r['name']for r in registrations.values());save('all-eighteen-Jobs-final',jobs())
starts=[json.loads((O/('start-'+r+'.json')).read_text())['at_UTC']for r in ROLES];last=json.loads((O/'Job-controller-terminal-positive_after.json').read_text())['status']['completionTime'];firstdt=datetime.datetime.fromisoformat(starts[0]);lastdt=datetime.datetime.fromisoformat(last.replace('Z','+00:00'));sequence_seconds=(lastdt-firstdt).total_seconds();assert 0<sequence_seconds<240
save('conclusion',{'status':'PASS_SCOPED_NET_K','case':CASE,'source_commit':PIN,'autonomy_authority':'user-2026-12-01-two-hour-continuation','case_sequence_attempts':1,'phase_starts':3,'per_role_attempts':1,'automatic_retries':0,'phase_outcomes':[{'role':s['role'],'outcome':s['transport_outcome'],'client_elapsed_ms':s['client_elapsed_ms']}for s in phase_summaries],'first_start_to_last_Job_completion_seconds':sequence_seconds,'connect_attempts_source_accounting':3,'application_write_calls':0,'Kafka_protocol_requests':0,'HTTP_requests':0,'topic_value_bytes':0,'credential_mounts':0,'actual_network_wire_packets':'NOT_MEASURED_KERNEL_SYN_RETRANSMITS_NOT_COUNTED','enforcement_join':'enforcement-join.json','actual_socket_and_installed_rule_evidence':True,'timeout_alone_PASS':False,'source_downward_UID_actualPod_and_image_profile_termination_match':True,'original_fifteen_UID_RV_unchanged':True,'all_four_client_Jobs_suspended':True,'all_eighteen_Jobs_suspended_active0':True,'negative_Job_namespace':NEGNS,'target_Kafka_Ready_spec_and_binding_unchanged':True,'existing_networkpolicy_RV_spec_unchanged':True,'new_namespace_and_single_image_get_role_retained':True,'deletion_policy_changed':False,'external_notifications':False,'NET_H_retried':False,'next_case_enabled':False})
now=datetime.datetime.now(datetime.timezone.utc);save('custody',{'exported_UTC':now.isoformat(),'retain_until_at_least_UTC':(now+datetime.timedelta(days=7)).isoformat(),'second_copy':'docs/reviews/r3-net-k-pass-2026-12-01/','automatic_deletion':False,'credentials_exported':False})
save('session-closeout',{'status':'PASS_SCOPED_NET_K_AND_PRESERVATION','original_fifteen_UID_RV_unchanged':True,'all_eighteen_Jobs_suspended_active0':True,'namespaces':JOB_NAMESPACES,'four_client_Job_mutations':0,'explicit_deletes':0,'Kafka_protocol_requests':0,'application_data_bytes':0,'case_attempts':1,'phase_attempts':3,'retries':0,'NET_H_restarted':False,'next_case_enabled':False})
print('NET-K scopedPASS: paired actual controls, intended ingress-drop flow join; all18Jobs suspended, original15unchanged',flush=True)
