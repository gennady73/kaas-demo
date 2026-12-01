"""Interactive memory-only CLI session; no automatic registration or probe start."""
import os,json,getpass,subprocess,time,datetime,hashlib,base64,hmac,sys,yaml
from pathlib import Path
G=Path('/home/gunger/Projects/kaas-solution/kaas-demo');R=G.parent;B=G/'packaging/r3-network-boundary-probe'
O=G/'qualification/r3/r3-02/net-h-v2-run-2026-12-01';O.mkdir(parents=True,exist_ok=True)
session_token=getpass.getpass('Sandbox bearer (memory only): ')
fd=os.memfd_create('kaas-net-h-v2-once',0)
cfg={'apiVersion':'v1','kind':'Config','clusters':[{'name':'sandbox','cluster':{'server':'https://api.ocp.rddgh.sandbox3088.opentlc.com:6443','certificate-authority':str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt')}}],'users':[{'name':'session','user':{'token':session_token}}],'contexts':[{'name':'sandbox','context':{'cluster':'sandbox','user':'session'}}],'current-context':'sandbox'}
os.write(fd,json.dumps(cfg).encode());cfg=None
ENV={k:v for k,v in os.environ.items() if k.lower() not in ['https_proxy','http_proxy','all_proxy']};ENV['KUBECONFIG']='/proc/self/fd/'+str(fd)
operations=[]
def save(name,data): (O/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
def oc(args,data=None,sensitive=False,check=True):
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','--cache-dir=/tmp/kaas-net-h-v2-once-cache']+args,input=data if data is not None else b'',capture_output=True,env=ENV,pass_fds=(fd,),timeout=25)
 operations.append({'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'args':args,'exit_code':p.returncode,'sensitive_response_discarded':sensitive});save('operations',operations)
 if check and p.returncode:
  if not sensitive:print(p.stderr.decode()[:900],flush=True)
  raise RuntimeError('oc_failed_'+str(p.returncode))
 return p

def get(resource,ns=None,name=None,optional=False):
 p=oc(['get',resource]+([name] if name else [])+(['-n',ns] if ns else [])+['-o','json'],sensitive=resource in ['secret','secrets'],check=not optional)
 if p.returncode:
  if optional and 'NotFound' in p.stderr.decode():return None
  raise RuntimeError('optional_get_failed_not404')
 return json.loads(p.stdout)
JOBS=['kaas-r2-native-client','kaas-r2-native-client-02e2e2f-r2','kaas-r2-native-client-351528d-r2','kaas-r2-native-client-05a3f2d-r2','kaas-r3-auth-96b046d-r1','kaas-r3-kca-v1-r1','kaas-r3-kca-v2-r1','kaas-r3-khost-v2-r1','kaas-r3-meta-v1-r1','kaas-r3-admin-v1-r1','kaas-r3-hca-v1-r1','kaas-r3-hhost-v1-r1','kaas-r3-net-h-positive-before-v1','kaas-r3-net-h-negative-v1','kaas-r3-net-h-positive-after-v1','kaas-r3-net-k-positive-before-v1','kaas-r3-net-k-negative-v1','kaas-r3-net-k-positive-after-v1']
def jobs():
 result=[]
 for name in JOBS:
  d=get('job','kaas-r3-negative-peer' if name=='kaas-r3-net-k-negative-v1' else 'kaas-demo',name);x={'name':name,'uid':d['metadata']['uid'],'resourceVersion':d['metadata']['resourceVersion'],'suspend':d['spec'].get('suspend'),'active':d.get('status',{}).get('active',0)}
  if x['suspend'] is not True or x['active']!=0:raise RuntimeError('protected_job_not_suspended')
  result.append(x)
 return result
V2=G/'packaging/r3-net-h-v2'
import importlib.util
spec=importlib.util.spec_from_file_location('guards',V2/'collector/validate_source_pod.py');guards=importlib.util.module_from_spec(spec);spec.loader.exec_module(guards)
live_started=False
try:
 if oc(['whoami']).stdout.decode().strip()!='admin':raise RuntimeError('unexpected_identity')
 save('protected-jobs-before',jobs());print('SESSION_READY',flush=True)
 for line in sys.stdin:
  line=line.strip()
  if line=='EXIT':break
  if line:
   try:exec(compile(Path(line).read_text(),line,'exec'),globals());print('STAGE_COMPLETE',flush=True)
   except Exception as e:
    import traceback
    traceback.print_tb(e.__traceback__);save('stage-error',{'type':type(e).__name__,'reason':str(e) if isinstance(e,(RuntimeError,AssertionError)) else 'LOCAL_ERROR'});print('STAGE_FAILED',type(e).__name__,flush=True)
finally:
 try:save('protected-jobs-close',jobs())
 except Exception as e:save('close-check-error',{'type':type(e).__name__})
 session_token='';os.close(fd)
