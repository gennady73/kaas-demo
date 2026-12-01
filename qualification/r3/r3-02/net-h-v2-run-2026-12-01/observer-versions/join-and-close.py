import re
assert started_roles==ROLES and len(phase_summaries)==3 and all(s['observation_acceptable_to_continue']for s in phase_summaries)
assert [s['transport_outcome']for s in phase_summaries]==['CONNECTED','TIMEOUT','CONNECTED']
negative=(O/'OVN-trace-negative.txt').read_text();physical=(O/'OVS-ofproto-trace-negative.txt').read_text();after=(O/'OVS-ofproto-trace-positive_after.txt').read_text()
ni=json.loads((O/'trace-input-negative.json').read_text());pi=json.loads((O/'OVS-trace-input-negative.json').read_text());ai=json.loads((O/'OVS-trace-input-positive_after.json').read_text())
assert ni['OVN_trace_exit']==pi['exit_code']==ai['exit_code']==0
allow=re.findall(r'^\s*\d+\. ls_in_acl_after_lb_eval[^\n]*tcp.dst\s*==\s*8443[^\n]*priority 2001, uuid ([a-f0-9]{8})',negative,re.M)
deny=re.findall(r'^\s*\d+\. ls_out_acl_eval[^\n]*reg0\[9\] == 1[^\n]*priority 2000, uuid ([a-f0-9]{8})',negative,re.M)
assert len(allow)==len(deny)==1
assert 'outport = "kaas-demo_'+sink['metadata']['name']+'"'in negative
assert physical.rstrip().endswith('Datapath actions: drop')and 'cookie 0x'+deny[0]in physical and 'cookie 0x'+allow[0]in physical
assert not after.rstrip().endswith('Datapath actions: drop')
target_lport='kaas-demo_'+sink['metadata']['name']
target_port=ovnexec('ovn-controller',['ovs-vsctl','--timeout=3','--data=bare','--no-heading','--columns=ofport','find','Interface','external_ids:iface-id='+target_lport]);target_ofport=target_port.stdout.decode().strip();assert target_ofport.isdigit()and 'output:'+target_ofport in after
save('target-installed-ofport',{'logical_port':target_lport,'ofport':target_ofport,'positive_after_replay_outputs_target':True})
current_acls=nbtable('ACL','_uuid,name,external_ids,priority,direction,match,action,tier');save('current-ACLs-for-enforcement-join',current_acls);ids=[a['_uuid'][1]for a in current_acls]
joined={}
for kind,prefix in [('destination_ingress',deny[0])]:
 rr=ovnexec('nbdb',['ovn-sbctl','--db=unix:/var/run/ovn/ovnsb_db.sock','--timeout=4','--format=json','--columns=_uuid,external_ids,pipeline,table_id,match,actions','list','Logical_Flow',prefix]);sd=json.loads(rr.stdout);rows=[dict(zip(sd['headings'],row))for row in sd['data']];assert len(rows)==1;row=rows[0];save(kind+'-SB-logical-flow',row)
 hint=dict(row['external_ids'][1])['stage-hint'];full=guards.resolve_stage_hint(hint,ids);acl=next(a for a in current_acls if a['_uuid'][1]==full);save(kind+'-NB-ACL',acl)
 if kind=='destination_ingress':assert row['pipeline']=='egress'and 'outport'in row['match']and acl['name']=='NP:kaas-demo:Ingress'and acl['action']=='drop'
 else:assert row['pipeline']=='ingress'and acl['action']=='allow-related'and registrations['negative']['name']in json.dumps(acl)
 joined[kind]={'SB_UUID':row['_uuid'][1],'OpenFlow_cookie_prefix':prefix,'NB_ACL_UUID':full,'NB_name':acl['name'],'stage_hint':hint,'unique_current_NB_hint_resolution':True}
source_acl_candidates=[acl for acl in current_acls if acl['name']=='NP:kaas-demo:'+registrations['negative']['name']+':Egress:0' and acl['action']=='allow-related' and acl['direction']=='from-lport' and acl['match']in negative]
assert len(source_acl_candidates)==1
sa=source_acl_candidates[0]
joined['source_egress']={'captured_SB_UUID_prefix':allow[0],'OpenFlow_cookie_prefix':allow[0],'NB_ACL_UUID':sa['_uuid'][1],'NB_name':sa['name'],'join_method':'Exact full NB ACL predicate in captured source allow trace, actual inport/target/addressset/port plus physical matching cookie; destination stagehint independently resolved','postcompletion_SB_row':'No longer available when queried after source Pod network completion; original failed read preserved; no connect repeated','actual_captured_predicate':sa['match']}
save('postcompletion-source-flow-limitation',{'source_SB_prefix':allow[0],'status':'SOURCE_SB_ROW_UNAVAILABLE_AFTER_SOURCE_NETWORK_COMPLETION','read_only_query_failed':True,'captured_OVN_OpenFlow_and_exact_NB_predicate_retained':True,'destination_SB_NB_stagehint_join_required':True,'application_probe_repeated':False})
save('enforcement-join',{'status':'PASS_SCOPED_NET_H_CORROBORATED','actual_TCP_outcomes':['CONNECTED','TIMEOUT','CONNECTED'],'source_Pod_UID':ni['source_Pod_UID'],'source_IP':ni['source_IP'],'target_pin':binding,'same_worker':targetnode,'joined_installed_rules':joined,'negative_replay_final_action':'drop','positive_after_target_ofport':target_ofport,'timeout_alone_PASS':False,'simulation_scope':'Representative SYN45000; actual source IP/MAC/ofport and target; two explicit new conntrack zones; no packet/--generate supplied. Not actual packet capture, ephemeral-port observation, wire-count or attribution of aggregate counters.'})
latest,_=capture_binding();assert all(latest[k]==binding[k]for k in identity);save('target-after',latest)
depafter=get('deployment','kaas-demo','kaas-r2-evidence');save('sink-deployment-after',depafter);assert depafter['spec']==dep['spec']and depafter['metadata']['generation']==dep['metadata']['generation']and depafter['status']['observedGeneration']==depafter['metadata']['generation']and depafter['status'].get('readyReplicas')==depafter['status'].get('availableReplicas')==1
current=get('networkpolicies','kaas-demo');save('networkpolicies-after',current)
for old in policies['items']:
 pp=next(p for p in current['items']if p['metadata']['uid']==old['metadata']['uid']);assert pp['spec']==old['spec']and pp['metadata']['resourceVersion']==old['metadata']['resourceVersion']
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text());save('protected-jobs-after',jobs())
newjobs=[]
for role,r in registrations.items():
 j=get('job','kaas-demo',r['name']);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0;save('Job-final-'+role,j);newjobs.append({'name':r['name'],'uid':j['metadata']['uid'],'resourceVersion':j['metadata']['resourceVersion'],'suspend':True,'active':0})
save('all-twenty-one-named-Jobs-final',jobs()+newjobs)
start=datetime.datetime.fromisoformat(json.loads((O/'start-positive_before.json').read_text())['at_UTC']);end=datetime.datetime.fromisoformat(json.loads((O/'Job-controller-terminal-positive_after.json').read_text())['status']['completionTime'].replace('Z','+00:00'));elapsed=(end-start).total_seconds();assert 0<elapsed<240
save('conclusion',{'status':'PASS_SCOPED_NET_H','case':CASE,'package_commit':PIN,'runtime_source_commit':'40868097f633d2b095ae87448e5c6042f8043d26','authority':'User:one bounded NET-H v2 from fb95764','revised_case_sequence_attempts':1,'phase_starts':3,'automatic_retries':0,'phase_outcomes':[{'role':s['role'],'outcome':s['transport_outcome'],'client_elapsed_ms':s['client_elapsed_ms']}for s in phase_summaries],'first_start_to_last_Job_completion_seconds':elapsed,'connect_attempts_source_accounting':3,'application_write_calls':0,'Kafka_protocol_requests':0,'HTTP_requests':0,'topic_value_bytes':0,'credential_mounts':0,'timeout_alone_PASS':False,'actual_socket_and_installed_rule_join':True,'original_eighteen_Job_UID_RV_unchanged':True,'all_four_client_Jobs_unchanged_suspended':True,'all_twenty_one_named_Jobs_suspended_active0':True,'sink_Ready_spec_generation_binding_unchanged':True,'preexisting_policy_RV_spec_unchanged':True,'deletion_policy_changed':False,'external_notifications':False,'original_inconclusive_NET_H_capsule_unchanged':True,'next_case_enabled':False})
now=datetime.datetime.now(datetime.timezone.utc);save('custody',{'exported_UTC':now.isoformat(),'retain_until_at_least_UTC':(now+datetime.timedelta(days=7)).isoformat(),'second_copy':'docs/reviews/r3-net-h-v2-pass-2026-12-01/','automatic_deletion':False,'credentials_exported':False});save('session-closeout',{'status':'SCOPED_NET_H_PASS_AND_PRESERVATION','protected_eighteen_Job_UID_RV_unchanged':True,'all_twenty_one_named_Jobs_suspended_active0':True,'four_client_Job_mutations':0,'explicit_deletes':0,'application_value_bytes':0,'next_case_enabled':False})
print('NET-H v2 scoped PASS; original18Jobs unchanged, all21namedJobs suspended; no topicdata or deletion',flush=True)
