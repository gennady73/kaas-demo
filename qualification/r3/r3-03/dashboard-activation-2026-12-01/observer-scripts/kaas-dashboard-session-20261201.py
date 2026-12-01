"""Memory-only session for bounded readiness, followed only by separately checked stages."""
import os,json,getpass,subprocess,time,datetime,hashlib,sys,ssl,urllib.request,urllib.parse,urllib.error,yaml
from pathlib import Path
R=Path('/home/gunger/Projects/kaas-solution');G=R/'kaas-demo';O=G/'qualification/r3/r3-03/dashboard-activation-2026-12-01';O.mkdir(parents=True,exist_ok=True)
session_token=getpass.getpass('Sandbox token (memory only): ')
fd=os.memfd_create('kaas-dashboard-readiness',0)
cfg={'apiVersion':'v1','kind':'Config','clusters':[{'name':'sandbox','cluster':{'server':'https://api.ocp.rddgh.sandbox3088.opentlc.com:6443','certificate-authority':str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt')}}],'users':[{'name':'session','user':{'token':session_token}}],'contexts':[{'name':'sandbox','context':{'cluster':'sandbox','user':'session'}}],'current-context':'sandbox'}
os.write(fd,json.dumps(cfg).encode());cfg=None
ENV={k:v for k,v in os.environ.items()if k.lower()not in ['http_proxy','https_proxy','all_proxy']};ENV['KUBECONFIG']='/proc/self/fd/'+str(fd)
operations=[]
def save(name,obj):(O/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
def oc(args,data=None,check=True):
 assert args[0]in ['get','auth','whoami']
 if args[0]=='get':assert args[1]not in ['secret','secrets']and '--raw'not in args
 if args[0]=='auth':assert args[1]=='can-i'
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','--cache-dir=/tmp/kaas-dashboard-oc-cache']+args,env=ENV,capture_output=True,input=data,pass_fds=(fd,),timeout=25)
 operations.append({'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'args':args,'exit_code':p.returncode});save('operations',operations)
 if p.returncode and check:
  code='UNAUTHORIZED'if b'Unauthorized'in p.stderr else'TIMEOUT'if b'timeout'in p.stderr.lower()else'TLS_OR_CLI_ERROR';raise RuntimeError(code)
 return p

def get(kind,ns=None,name=None,optional=False):
 p=oc(['get',kind]+([name]if name else[])+(['-n',ns]if ns else[])+['-o','json'],check=not optional)
 if p.returncode:
  if optional and b'NotFound'in p.stderr:return None
  raise RuntimeError('optional_GET_failed')
 return json.loads(p.stdout)
def meta(d):return {k:d['metadata'][k]for k in ['name','namespace','uid','resourceVersion','generation']if k in d['metadata']}
NAMES=['kaas-r2-native-client','kaas-r2-native-client-02e2e2f-r2','kaas-r2-native-client-351528d-r2','kaas-r2-native-client-05a3f2d-r2']
def jobs():
 allj=get('jobs','kaas-demo')['items'];named={x['metadata']['name']:x for x in allj};rows=[]
 assert not any(x.get('status',{}).get('active',0)>0 for x in allj),'active_test_Job'
 for n in NAMES:
  d=named[n];row={**meta(d),'suspend':d['spec'].get('suspend'),'active':d.get('status',{}).get('active',0)};assert row['suspend']is True and row['active']==0,'client_not_suspended';rows.append(row)
 return rows
try:
 assert oc(['whoami']).stdout.decode().strip()=='admin';save('client-Jobs-before',jobs());print('MEMORY_SESSION_READY',flush=True)
 for line in sys.stdin:
  path=line.strip()
  if path=='EXIT':break
  if path:
   try:exec(compile(Path(path).read_text(),path,'exec'),globals());print('STAGE_COMPLETE',flush=True)
   except Exception as e:save('stage-error',{'type':type(e).__name__,'reason':str(e)if isinstance(e,(RuntimeError,AssertionError))else'LOCAL_STAGE_ERROR'});print('STAGE_FAILED',type(e).__name__,str(e)if isinstance(e,(RuntimeError,AssertionError))else'',flush=True)
finally:
 try:save('client-Jobs-close',jobs())
 except Exception as e:save('close-readiness-error',{'type':type(e).__name__})
 session_token='';os.close(fd);save('session-closeout',{'memory_only_session_closed':True,'persistent_credentials_written':False,'live_tests_run':0,'Kafka_topic_data_sent':0});print('SESSION_CLOSED',flush=True)
