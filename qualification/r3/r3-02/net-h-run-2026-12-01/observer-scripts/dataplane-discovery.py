targetnode=sink['spec']['nodeName'];ovn=next(p for p in ovnpods if p['spec'].get('nodeName')==targetnode and any(c['name']=='nbdb'for c in p['spec']['containers']));OVNPOD=ovn['metadata']['name']
cmd=['exec','-n','openshift-ovn-kubernetes',OVNPOD,'-c','nbdb','--','sh','-c','command -v ovn-nbctl; command -v ovn-trace; ls /var/run/ovn; ovn-nbctl --version']
p=oc(cmd,check=False);save('OVN-tool-discovery',{'Pod':OVNPOD,'node':targetnode,'exit_code':p.returncode,'stdout':p.stdout.decode(),'stderr':p.stderr.decode()})
print(p.stdout.decode()[:3500],flush=True)
