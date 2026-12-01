# Set ROLE in a separate explicit stage before each invocation; never loop into a new phase.
assert ROLE in ROLES
if 'sequence_started'not in globals():sequence_started=time.monotonic();started_roles=[];phase_summaries=[]
assert ROLE==ROLES[len(started_roles)]and ROLE not in started_roles
if ROLE!='positive_before':assert phase_summaries[-1]['observation_acceptable_to_continue']is True
assert time.monotonic()-sequence_started<195 and time.time()+50<WINDOW_END
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
latest,_=capture_binding();assert all(latest[k]==binding[k]for k in identity);save('target-prestart-'+ROLE,latest)
r=registrations[ROLE];NAME=r['name'];SOURCE_NS=r['namespace'];cm=get('configmap',SOURCE_NS,r['cmname']);assert cm['immutable']is True and hashlib.sha256(cm['data']['profile.json'].encode()).hexdigest()==approvals[ROLE]
for n in ['observe.py','source-lock.json']:assert cm['data'][n]==(B/'source'/n).read_text()
j=get('job',SOURCE_NS,NAME);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0
patch=[{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':j['metadata']['resourceVersion']},{'op':'test','path':'/spec/suspend','value':True},{'op':'replace','path':'/spec/suspend','value':False}]
save('start-'+ROLE,{'role':ROLE,'Job':NAME,'UID':j['metadata']['uid'],'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'one_connect_attempt_max':1});started_roles.append(ROLE);watch=time.monotonic();polls=[];captured=False
try:
 oc(['patch','job',NAME,'-n',SOURCE_NS,'--type=json','-p',json.dumps(patch)])
 while time.monotonic()-watch<45:
  j=get('job',SOURCE_NS,NAME);podlist=json.loads(oc(['get','pods','-n',SOURCE_NS,'-l','job-name='+NAME,'-o','json']).stdout)['items'];assert len(podlist)<=1
  polls.append({'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'Job_status':j.get('status',{}),'Pods':[{'name':p['metadata']['name'],'phase':p.get('status',{}).get('phase'),'containerStatuses':p.get('status',{}).get('containerStatuses',[])}for p in podlist]});save('polls-'+ROLE,polls)
  if podlist and podlist[0].get('status',{}).get('podIP')and not captured:
   src=podlist[0];save('source-Pod-capture-'+ROLE,src);captured=True
   annotations=json.loads(src['metadata']['annotations']['k8s.ovn.org/pod-networks'])['default'];dstannotations=json.loads(sink['metadata']['annotations']['k8s.ovn.org/pod-networks'])['default']
   assert guards.validate_source_pod(src,namespace=SOURCE_NS,node=targetnode,labels=bundles[ROLE][-1]['spec']['template']['metadata']['labels'],job_uid=j['metadata']['uid'])==src['metadata']['uid']
   expected_labels=bundles[ROLE][-1]['spec']['template']['metadata']['labels'];assert all(src['metadata']['labels'].get(k)==v for k,v in expected_labels.items())
   source_lport=SOURCE_NS+'_'+src['metadata']['name'];src_ip=src['status']['podIP'];src_mac=annotations['mac_address'];dst_mac=dstannotations['mac_address']
   microflow=f'inport == "{source_lport}" && eth.src == {src_mac} && eth.dst == {dst_mac} && ip4.src == {src_ip} && ip4.dst == {binding["address"]} && ip.ttl == 64 && tcp.src == 45000 && tcp.dst == 8443 && tcp.flags == 2'
   trace=ovnexec('ovn-controller',['ovn-trace','--db=unix:/var/run/ovn/ovnsb_db.sock','--detailed','--ovs','--ct=new','--ct=new',targetnode,microflow],check=False)
   (O/('OVN-trace-'+ROLE+'.txt')).write_bytes(trace.stdout);(O/('OVN-trace-'+ROLE+'.stderr.txt')).write_bytes(trace.stderr)
   save('trace-input-'+ROLE,{'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_Pod_UID':src['metadata']['uid'],'source_IP':src_ip,'source_MAC':src_mac,'target_IP':binding['address'],'target_MAC':dst_mac,'source_logical_port':source_lport,'OVN_Pod':OVNPOD,'node':targetnode,'microflow':microflow,'OVN_trace_exit':trace.returncode,'synthetic_readonly_no_packet_generation':True,'source_TCP_port_in_trace':45000,'source_TCP_port_claim':'Representative SYN, not actual ephemeral source port; no packet capture claim'})
   # Physical installed OpenFlow replay only; no packet bytes or --generate option.
   ofport=ovnexec('ovn-controller',['ovs-vsctl','--timeout=3','--data=bare','--no-heading','--columns=ofport','find','Interface','external_ids:iface-id='+source_lport],check=False)
   port=ofport.stdout.decode().strip();save('OVS-ofport-'+ROLE,{'exit_code':ofport.returncode,'stdout':port,'stderr':ofport.stderr.decode()})
   if ofport.returncode==0 and port.isdigit():
    flow=f'in_port={port},tcp,dl_src={src_mac},dl_dst={dst_mac},nw_src={src_ip},nw_dst={binding["address"]},nw_ttl=64,tp_src=45000,tp_dst=8443,tcp_flags=0x002'
    physical=ovnexec('ovn-controller',['ovs-appctl','ofproto/trace','br-int',flow,'--ct-next','trk,new','--ct-next','trk,new'],check=False)
    (O/('OVS-ofproto-trace-'+ROLE+'.txt')).write_bytes(physical.stdout);(O/('OVS-ofproto-trace-'+ROLE+'.stderr.txt')).write_bytes(physical.stderr);save('OVS-trace-input-'+ROLE,{'at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_Pod_UID':src['metadata']['uid'],'ofport':port,'flow':flow,'exit_code':physical.returncode,'synthetic_readonly_no_generated_or_packet_argument':True})
  if podlist and podlist[0].get('status',{}).get('phase')in ['Succeeded','Failed']:break
  if any(c['type']=='Failed'and c['status']=='True'for c in j.get('status',{}).get('conditions',[])):break
  time.sleep(.4)
 else:raise RuntimeError('role_external_watchdog')
except BaseException:
 oc(['patch','job',NAME,'-n',SOURCE_NS,'--type=json','-p',json.dumps([{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'replace','path':'/spec/suspend','value':True}])],check=False)
 save('role-failure-'+ROLE,{'status':'INCONCLUSIVE_START_OR_WATCH','automatic_retry':False});raise
save('Job-terminal-'+ROLE,j);assert len(podlist)==1;pod=podlist[0];save('Pod-terminal-'+ROLE,pod)
logs=oc(['logs','-n',SOURCE_NS,pod['metadata']['name'],'-c','tcp-observation','--limit-bytes=16384'],check=False);(O/('stdout-'+ROLE+'.txt')).write_bytes(logs.stdout)
summary={'role':ROLE,'status':'INCONCLUSIVE','observation_acceptable_to_continue':False,'Job':NAME,'pod_name':pod['metadata']['name'],'external_seconds':round(time.monotonic()-watch,3),'qualification':'NOT_ESTABLISHED','actual_imageID':pod['status'].get('containerStatuses',[{}])[0].get('imageID')}
try:
 cs=pod['status']['containerStatuses'][0];term=cs['state']['terminated'];message=term['message'];(O/('termination-'+ROLE+'.json')).write_text(message+'\n');result=json.loads(logs.stdout);assert result==json.loads(message);save('result-'+ROLE,result)
 assert logs.returncode==0 and result['schema']=='kaas-r3-network-observation/v1'and result['case']==CASE and result['role']==ROLE and result['source_resource_commit']==PIN and result['run_id']=='r3-net-h-v2-r1'
 assert result['profile_sha256']==approvals[ROLE]and result['source_lock_sha256']==hashlib.sha256((B/'source/source-lock.json').read_bytes()).hexdigest()
 assert result['source_pod_uid']==pod['metadata']['uid']and result['source_namespace']==SOURCE_NS and all(result['target_pin'][k]==binding[k]for k in identity)
 assert result['connect_start_attempts']==1 and all(result[k]==0 for k in ['application_write_calls','Kafka_requests','HTTP_requests','topic_value_bytes','credential_mounts'])
 assert result['elapsed_ms']<12000 and cs['restartCount']==0 and cs['imageID'].endswith(profiles[ROLE]['runtime_image_reference'].split('@')[1])
 summary.update(transport_outcome=result.get('transport_outcome'),client_elapsed_ms=result['elapsed_ms'],source_Pod_UID=pod['metadata']['uid'],source_IP=pod['status']['podIP'],source_labels=pod['metadata']['labels'],stdout_termination_match=True,actual_SCC=pod['metadata'].get('annotations',{}).get('openshift.io/scc'))
 if ROLE=='negative'and result['transport_outcome']=='CONNECTED':summary.update(status='FAIL_FORBIDDEN_SOURCE_CONNECTED')
 else:
  assert result['status']=='OBSERVATION_COMPLETE_NOT_QUALIFICATION'and pod['status']['phase']=='Succeeded'and term['exitCode']==0 and term['reason']=='Completed'
  assert result['transport_outcome']in (['TIMEOUT','REFUSED']if ROLE=='negative'else['CONNECTED'])
  summary.update(status='OBSERVATION_VALID_NOT_SECURITY_PASS',observation_acceptable_to_continue=True)
except Exception as e:summary['validation_error']=type(e).__name__
# Observe controller terminal condition then suspend only this new Job.
for attempt in range(5):
 j=get('job',SOURCE_NS,NAME)
 if any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[])):break
 time.sleep(.4)
assert any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[]))
save('Job-controller-terminal-'+ROLE,j);oc(['patch','job',NAME,'-n',SOURCE_NS,'--type=json','-p',json.dumps([{'op':'test','path':'/metadata/uid','value':j['metadata']['uid']},{'op':'replace','path':'/spec/suspend','value':True}])]);j=get('job',SOURCE_NS,NAME);assert j['spec']['suspend']is True and j.get('status',{}).get('active',0)==0;save('Job-suspended-'+ROLE,j)
latest,_=capture_binding();assert all(latest[k]==binding[k]for k in identity);save('target-after-'+ROLE,latest)
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
phase_summaries.append(summary);save('phase-summaries',phase_summaries)
print('NET-H v2 phase',ROLE,summary.get('transport_outcome'),summary['status'],'newJob suspended; prior18unchanged',flush=True)
