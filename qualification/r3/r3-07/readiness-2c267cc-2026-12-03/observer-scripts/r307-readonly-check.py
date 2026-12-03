import sys,ssl,urllib.request,urllib.parse,urllib.error,re
sys.dont_write_bytecode=True
D=G/'packaging/r3-recovery/driver';sys.path.insert(0,str(D));import adapter
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=G,text=True).strip()=='2c267ccb450e96dbe0005ed0eeaadf8ef581fb0c'
profile=json.loads((D/'profile.disabled.json').read_text());lockraw=(D/'implementation-lock.json').read_bytes();lock=json.loads(lockraw)
for name,digest in lock.items():assert hashlib.sha256((G/name).read_bytes()).hexdigest()==digest
ro_requests=[]
def readonly_runner(command,**kwargs):
 args=command[2:];assert command[0]=='oc'and command[1]=='--request-timeout=15s'
 if args[0]=='get':
  assert args[1]not in ['secret','secrets']
  if args[1]=='--raw':assert re.fullmatch(r'/api/v1/namespaces/kaas-kafka/pods/kaas-dev-dual-role-[012]:9404/proxy/metrics',args[2])
 elif args[0]=='exec':assert args==['exec','-n','kaas-kafka',adapter.TARGET,'-c','kafka','--','/bin/sh','-c',adapter.PROCESS]
 else:raise RuntimeError('READ_ONLY_WRAPPER_BLOCKED_'+args[0])
 p=subprocess.run(command,env=ENV,pass_fds=(fd,),input=kwargs.get('input'),capture_output=True,timeout=25);ro_requests.append({'verb':args[0],'args':args[:6]if args[0]=='exec'else args,'exit_code':p.returncode});save('read-only-command-audit',ro_requests);return p
port=adapter.OCAdapter(O,profile,enabled=True,runner=readonly_runner);port.expected_lock=hashlib.sha256(lockraw).hexdigest();snapshot=port.inventory();save('inventory-before',snapshot);print('READINESS_HEALTH',snapshot['ready'],'ACTIVE_JOBS',snapshot['active_jobs'],flush=True)
if snapshot['ready']and snapshot['active_jobs']==0:
 binding=port.bind_process();save('observed-process-binding',binding);print('OBSERVED_BINDING',json.dumps(binding),flush=True)
else:binding=None;print('READINESS_STOP_NO_BINDING',flush=True)
