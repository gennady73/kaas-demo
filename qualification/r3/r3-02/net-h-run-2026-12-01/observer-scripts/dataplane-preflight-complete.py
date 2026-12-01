"""Complete discovery using successful NB reads already held in memory; normalize OVSDB singleton/set UUID encoding."""
selectedgroups=[p for p in portgroups if 'kaas-demo'in json.dumps(p)]
selectedacls=[a for a in acls if 'kaas-demo'in json.dumps(a)or any(a['_uuid']in (p['acls'][1]if p['acls'][0]=='set'else[p['acls']])for p in selectedgroups)]
selectedsets=[a for a in addresssets if 'kaas-demo'in json.dumps(a)]
save('OVN-PortGroups-before',selectedgroups);save('OVN-ACLs-before',selectedacls);save('OVN-AddressSets-before',selectedsets)
assert selectedgroups and selectedacls
helpout=ovnexec('nbdb',['ovn-trace','--help']);(O/'ovn-trace-help.txt').write_bytes(helpout.stdout)
vs=ovnexec('ovn-controller',['sh','-c','command -v ovs-vsctl; command -v ovs-appctl; command -v ovs-ofctl; ovs-vsctl --version'],check=False);save('OVS-tool-discovery',{'exit_code':vs.returncode,'stdout':vs.stdout.decode(),'stderr':vs.stderr.decode()})
print('OVN relevant groups',len(selectedgroups),'ACLs',len(selectedacls),'addresssets',len(selectedsets),flush=True)
print(vs.stdout.decode()[:500],flush=True)
save('dataplane-readiness',{'status':'READ_ONLY_INSTALLED_OVN_CONFIGURATION_ACCESSIBLE','OVN_Pod':OVNPOD,'target_node':targetnode,'intended_enforcement':'Sink ingress policy plus namespace default deny; actual runtime source/flow join pending','no_data_packets_generated':True})

save('collector-normalization',{'status':'RESOLVED_BEFORE_RUNTIME','original_stage_error':'Local TypeError on OVSDB single UUID versus set; no mutation or probe start','correction':'Normalize singleton uuid and set forms before joining PortGroup ACL references','original_NB_reads_reused':True,'probe_attempts_at_correction':0})
