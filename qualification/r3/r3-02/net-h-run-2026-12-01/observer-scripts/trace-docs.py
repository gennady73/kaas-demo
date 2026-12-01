r=ovnexec('nbdb',['sh','-c','zcat /usr/share/man/man8/ovn-trace.8.gz'],check=False);(O/'ovn-trace-installed-man.txt').write_bytes(r.stdout)
s=r.stdout.decode();index=s.find('ct=');print(s[max(0,index-500):index+1800],flush=True)
r=ovnexec('ovn-controller',['ovs-appctl','list-commands']);commands=[x for x in r.stdout.decode().splitlines()if 'ofproto/trace'in x];save('OVS-trace-command-contract',commands);print(commands,flush=True)
# Read-only sink logical port used as future trace target; no synthetic/data packet sent.
r=ovnexec('nbdb',['ovn-nbctl','--db=unix:/var/run/ovn/ovnnb_db.sock','--timeout=4','--format=json','--columns=_uuid,name,addresses,options,external_ids','find','Logical_Switch_Port','name=kaas-demo_'+sink['metadata']['name']]);save('sink-logical-port-before',json.loads(r.stdout));assert json.loads(r.stdout)['data']
