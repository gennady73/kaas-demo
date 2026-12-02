import json,os,sys,getpass,ssl,urllib.request,urllib.error,urllib.parse,datetime,time,hashlib,copy,subprocess,yaml
from pathlib import Path
R=Path('/home/gunger/Projects/kaas-solution');G=R/'kaas-demo';O=G/'qualification/r3/r3-05/monitoring-activation-2026-12-02';O.mkdir(parents=True,exist_ok=True)
token=getpass.getpass('Sandbox token (memory only): ')
base='https://api.ocp.rddgh.sandbox3088.opentlc.com:6443';ctx=ssl.create_default_context(cafile=str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt'))
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx),NoRedirect());calls=[]
def save(n,o):(O/(n+'.json')).write_text(json.dumps(o,indent=2)+'\n')
def req(path,method='GET',body=None):
 assert path.startswith('/')
 if method!='GET':assert method=='PATCH' and path=='/apis/argoproj.io/v1alpha1/namespaces/openshift-gitops/applications/kaas-demo-observability'
 row={'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'path':path,'method':method};calls.append(row)
 try:
  headers={'Authorization':'Bearer '+token,'Accept':'application/json'}
  if body is not None:headers['Content-Type']='application/json-patch+json'
  with opener.open(urllib.request.Request(base+path,headers=headers,method=method,data=json.dumps(body).encode() if body is not None else None),timeout=20) as r:
   row['status']=r.status; data=r.read();save('requests',calls);return data
 except urllib.error.HTTPError as e:
  row['status']=e.code;save('requests',calls);raise RuntimeError('HTTP_'+str(e.code))
def get(path):return json.loads(req(path))
APP='/apis/argoproj.io/v1alpha1/namespaces/openshift-gitops/applications/kaas-demo-observability'
def jobs():
 rows=[]
 for ns in ['kaas-demo','kaas-kafka']:
  for j in get('/apis/batch/v1/namespaces/'+ns+'/jobs')['items']:
   rows.append({'namespace':ns,'name':j['metadata']['name'],'uid':j['metadata']['uid'],'resourceVersion':j['metadata']['resourceVersion'],'suspend':j['spec'].get('suspend',False),'active':j.get('status',{}).get('active',0)})
 assert all(j['active']==0 for j in rows),'active Job'
 for name in ['kaas-r2-native-client','kaas-r2-native-client-02e2e2f-r2','kaas-r2-native-client-351528d-r2','kaas-r2-native-client-05a3f2d-r2']:
  assert next(j for j in rows if j['name']==name)['suspend'] is True
 return sorted(rows,key=lambda j:(j['namespace'],j['name']))
try:
 before_jobs=jobs();save('jobs-before',before_jobs);print('MEMORY_SESSION_READY',len(before_jobs),flush=True)
 for line in sys.stdin:
  path=line.strip()
  if path=='EXIT':break
  if path:
   try:exec(compile(Path(path).read_text(),path,'exec'),globals());print('STAGE_COMPLETE',flush=True)
   except Exception as e:save('stage-error',{'type':type(e).__name__,'reason':str(e)[:250]});print('STAGE_FAILED',type(e).__name__,str(e)[:250],flush=True)
finally:
 try:
  after=jobs();save('jobs-close',after);save('job-preservation',{'all_job_states_exact':after==before_jobs})
 except Exception as e:save('close-error',{'type':type(e).__name__})
 token='';save('session-closeout',{'credential_persisted':False,'session_closed':True,'live_tests_run':False});print('SESSION_CLOSED',flush=True)
