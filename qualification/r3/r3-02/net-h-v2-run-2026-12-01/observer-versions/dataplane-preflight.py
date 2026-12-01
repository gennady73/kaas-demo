targetnode=sink['spec']['nodeName'];ovn=next(p for p in ovnpods if p['spec'].get('nodeName')==targetnode and any(c['name']=='nbdb'for c in p['spec']['containers']));OVNPOD=ovn['metadata']['name']
cmd=['exec','-n','openshift-ovn-kubernetes',OVNPOD,'-c','nbdb','--','sh','-c','command -v ovn-nbctl; command -v ovn-trace; ls /var/run/ovn; ovn-nbctl --version']
p=oc(cmd,check=False);save('OVN-tool-discovery',{'Pod':OVNPOD,'node':targetnode,'exit_code':p.returncode,'stdout':p.stdout.decode(),'stderr':p.stderr.decode()})
print(p.stdout.decode()[:3500],flush=True)

def ovnexec(container,args,check=True):return oc(['exec','-n','openshift-ovn-kubernetes',OVNPOD,'-c',container,'--']+args,check=check)
def nbtable(table,columns):
 r=ovnexec('nbdb',['ovn-nbctl','--db=unix:/var/run/ovn/ovnnb_db.sock','--timeout=4','--format=json','--columns='+columns,'list',table]);d=json.loads(r.stdout);return [dict(zip(d['headings'],row))for row in d['data']]
portgroups=nbtable('Port_Group','_uuid,name,external_ids,ports,acls');acls=nbtable('ACL','_uuid,name,external_ids,priority,direction,match,action,tier');addresssets=nbtable('Address_Set','_uuid,name,external_ids,addresses')
selectedgroups=[p for p in portgroups if 'kaas-demo'in json.dumps(p)]
selectedacls=[a for a in acls if 'kaas-demo'in json.dumps(a)or any(a['_uuid'][1]in guards.ovsdb_uuids(p['acls'])for p in selectedgroups)]
selectedsets=[a for a in addresssets if 'kaas-demo'in json.dumps(a)]
save('OVN-PortGroups-before',selectedgroups);save('OVN-ACLs-before',selectedacls);save('OVN-AddressSets-before',selectedsets)
assert selectedgroups and selectedacls
helpout=ovnexec('nbdb',['ovn-trace','--help']);(O/'ovn-trace-help.txt').write_bytes(helpout.stdout)
vs=ovnexec('ovn-controller',['sh','-c','command -v ovs-vsctl; command -v ovs-appctl; command -v ovs-ofctl; ovs-vsctl --version'],check=False);save('OVS-tool-discovery',{'exit_code':vs.returncode,'stdout':vs.stdout.decode(),'stderr':vs.stderr.decode()})
print('OVN relevant groups',len(selectedgroups),'ACLs',len(selectedacls),'addresssets',len(selectedsets),flush=True)
print(vs.stdout.decode()[:500],flush=True)
save('dataplane-readiness',{'status':'READ_ONLY_INSTALLED_OVN_CONFIGURATION_ACCESSIBLE','OVN_Pod':OVNPOD,'target_node':targetnode,'intended_enforcement':'Sink8443 ingress policy plus namespace default deny; actual runtime source/flow join pending','no_data_packets_generated':True})
