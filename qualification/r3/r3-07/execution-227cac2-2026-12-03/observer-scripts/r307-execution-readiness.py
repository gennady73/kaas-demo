sys.path.insert(0,str(G/'packaging/r3-recovery/driver'))
import adapter
from main import verify_lock
verify_lock()
profile_path=G/'packaging/r3-recovery/approval-2c267cc-2026-12-03/profile.disabled.json'
profile=json.loads(profile_path.read_text())
def execution_runner(args,**kw):
 kw['env']=ENV;kw['pass_fds']=(fd,)
 return subprocess.run(args,**kw)
port=adapter.OCAdapter(O,profile,enabled=True,runner=execution_runner)
port.expected_lock=hashlib.sha256((G/'packaging/r3-recovery/driver/implementation-lock.json').read_bytes()).hexdigest()
before=port.inventory(); assert before['ready'] and before['active_jobs']==0
assert before['brokers'][adapter.TARGET]['uid']=='a37dd96a-ff4d-48a0-892c-809bdd145120'
save('fresh-readiness',before);save('fresh-process-binding-observation',port.bind_process())
print(json.dumps({'readiness_pass':True,'broker_count':len(before['brokers']),'active_jobs':before['active_jobs'],'target_restarts':before['brokers'][adapter.TARGET]['restarts'],'target_uid':before['brokers'][adapter.TARGET]['uid'],'implementation_sha256':port.expected_lock}),flush=True)
