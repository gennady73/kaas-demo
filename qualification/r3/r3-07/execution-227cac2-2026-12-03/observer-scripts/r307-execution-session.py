import os,json,getpass,subprocess,time,datetime,hashlib,sys,yaml,ssl,urllib.request
from pathlib import Path
R=Path('/home/gunger/Projects/kaas-solution');G=R/'kaas-demo';O=G/'qualification/r3/r3-07/execution-227cac2-2026-12-03';O.mkdir(parents=True,exist_ok=True)
session_token=getpass.getpass('Sandbox token (memory only): ');fd=os.memfd_create('kaas-r304-preparation',0)
cfg={'apiVersion':'v1','kind':'Config','clusters':[{'name':'sandbox','cluster':{'server':'https://api.ocp.rddgh.sandbox3088.opentlc.com:6443','certificate-authority':str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt')}}],'users':[{'name':'session','user':{'token':session_token}}],'contexts':[{'name':'sandbox','context':{'cluster':'sandbox','user':'session'}}],'current-context':'sandbox'}
os.write(fd,json.dumps(cfg).encode());cfg=None;ENV={k:v for k,v in os.environ.items()if k.lower()not in ['http_proxy','https_proxy','all_proxy']};ENV['KUBECONFIG']='/proc/'+str(os.getpid())+'/fd/'+str(fd);ops=[]
def save(name,d):(O/(name+'.json')).write_text(json.dumps(d,indent=2)+'\n')
def oc(args,data=None,check=True):
 assert args[0]in ['whoami','get','auth']
 if args[0]=='get':assert args[1]not in ['secret','secrets']and '--raw'not in args
 if args[0]=='auth':assert args[1]=='can-i'
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=12s','--cache-dir=/tmp/kaas-r304-cache']+args,input=data,env=ENV,capture_output=True,pass_fds=(fd,),timeout=20)
 ops.append({'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'args':args,'exit_code':p.returncode});save('operations',ops)
 if check and p.returncode:raise RuntimeError('UNAUTHORIZED'if b'Unauthorized'in p.stderr else'CLI_OR_NETWORK_ERROR')
 return p
def get(kind,ns=None,name=None):return json.loads(oc(['get',kind]+([name]if name else[])+(['-n',ns]if ns else[])+['-o','json']).stdout)
def meta(d):return{k:d['metadata'][k]for k in ['name','namespace','uid','resourceVersion','generation']if k in d['metadata']}
NAMES=['kaas-r2-native-client','kaas-r2-native-client-02e2e2f-r2','kaas-r2-native-client-351528d-r2','kaas-r2-native-client-05a3f2d-r2']
def jobs():
 js={j['metadata']['name']:j for j in get('jobs','kaas-demo')['items']};rows=[]
 for n in NAMES:
  j=js[n];r={**meta(j),'suspend':j['spec'].get('suspend'),'active':j.get('status',{}).get('active',0)};assert r['suspend']is True and r['active']==0;rows.append(r)
 return rows
try:
 assert oc(['whoami']).stdout.decode().strip()=='admin';save('four-Jobs-before',jobs());print('MEMORY_SESSION_READY',flush=True)
 for line in sys.stdin:
  p=line.strip()
  if p=='EXIT':break
  if p:
   try:exec(compile(Path(p).read_text(),p,'exec'),globals());print('STAGE_COMPLETE',flush=True)
   except Exception as e:save('stage-error',{'type':type(e).__name__,'reason':str(e)if isinstance(e,(RuntimeError,AssertionError))else'LOCAL_ERROR'});print('STAGE_FAILED',type(e).__name__,str(e)if isinstance(e,(RuntimeError,AssertionError))else'',flush=True)
finally:
 try:save('four-Jobs-close',jobs())
 except Exception as e:save('close-check-error',{'type':type(e).__name__})
 session_token='';os.close(fd);save('session-closeout',{'memory_only_session_closed':True,'persistent_credentials_written':False,'original_four_client_Jobs_changed':False,'runtime_counts':'See sealed execution records; no automatic rerun'});print('SESSION_CLOSED',flush=True)
