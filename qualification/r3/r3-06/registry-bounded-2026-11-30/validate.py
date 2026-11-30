#!/usr/bin/env python3
"""Explicitly invoked bounded Registry validation. Credentials and OAuth state stay in RAM."""
import base64, datetime, getpass, hashlib, http.cookiejar, json, secrets, ssl, time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urlparse, parse_qs
from urllib.request import Request, build_opener, ProxyHandler, HTTPSHandler, HTTPRedirectHandler, HTTPCookieProcessor
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
API='https://api.ocp.rddgh.sandbox3088.opentlc.com:6443'
SSO='https://sso.apps.ocp.rddgh.sandbox3088.opentlc.com'
ISSUER=SSO+'/realms/kaas-c5-poc'
REG='https://kaas-c5-registry-api.apps.ocp.rddgh.sandbox3088.opentlc.com/apis/registry/v3'
UI='https://kaas-c5-registry-ui.apps.ocp.rddgh.sandbox3088.opentlc.com/'
JOBS=['kaas-r2-native-client','kaas-r2-native-client-02e2e2f-r2','kaas-r2-native-client-351528d-r2','kaas-r2-native-client-05a3f2d-r2']
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs): return None
class LoginForm(HTMLParser):
 def __init__(self): super().__init__();self.action=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='form' and a.get('id')=='kc-form-login':self.action=a.get('action')
def opener(ctx,cookies=None):
 return build_opener(ProxyHandler({}),HTTPSHandler(context=ctx),NoRedirect(),*([HTTPCookieProcessor(cookies)] if cookies is not None else []))
start=time.monotonic(); count=0
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':[], 'limits':{'seconds':900,'http_requests':180,'response_bytes':1048576},'kafka_requests':0,'cluster_writes':0}
def save(): (OUT/'result.json').write_text(json.dumps(record,indent=2)+'\n')
def req(op,method,url,body=None,headers=None):
 global count
 count+=1
 if count>180 or time.monotonic()-start>900:raise RuntimeError('bounded_request_or_time_limit')
 h=dict(headers or {})
 if isinstance(body,dict):body=json.dumps(body).encode();h['Content-Type']='application/json'
 try:r=op.open(Request(url,data=body,headers=h,method=method),timeout=20)
 except HTTPError as e:r=e
 data=r.read(1048577)
 if len(data)>1048576:raise RuntimeError('response_limit')
 return r.code,data,r.headers
kube=opener(ssl.create_default_context(cafile=str(ROOT/'config/environments/certificates/ocp-rddgh-api-ca.crt')))
public=ssl.create_default_context()
token=getpass.getpass('Sandbox bearer (memory only): ')
def kg(path):
 s,b,_=req(kube,'GET',API+path,headers={'Authorization':'Bearer '+token})
 if s!=200:raise RuntimeError('kubernetes_get_status_'+str(s))
 return json.loads(b)
def jobs():
 out=[]
 for n in JOBS:
  d=kg('/apis/batch/v1/namespaces/kaas-demo/jobs/'+n)
  x={'name':n,'uid':d['metadata']['uid'],'resourceVersion':d['metadata']['resourceVersion'],'suspend':d['spec'].get('suspend'),'active':d.get('status',{}).get('active',0)}
  out.append(x)
  if x['suspend'] is not True or x['active']!=0:raise RuntimeError('protected_job_not_suspended')
 return out
tokens={};owned=[];groups=[]
run='c0-r3-06-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)
record['run_id']=run
registry_http=opener(public)
def call(who,method,path,body=None):
 return req(registry_http,method,REG+path,body,{'Authorization':'Bearer '+tokens[who]})
def case(label,who,method,path,expected,body=None):
 s,b,_=call(who,method,path,body)
 row={'case':label,'principal':who,'method':method,'path':path,'expected':expected,'status':s,'pass':s in expected}
 if b:
  try:
   d=json.loads(b)
   if isinstance(d,dict) and 'error_code' in d:row['error_code']=d['error_code']
   if isinstance(d,dict) and 'name' in d and s>=400:row['error_name']=d['name']
  except (ValueError,TypeError):pass
 record['cases'].append(row);save();print(label,s,'PASS' if row['pass'] else 'FAIL',flush=True)
 if not row['pass']:raise RuntimeError('case_failed_'+label)
 return b
schema1={'type':'record','name':'ContinuityRecord','namespace':'kaas.validation','fields':[{'name':'id','type':'string'}]}
schema2={**schema1,'fields':schema1['fields']+[{'name':'note','type':['null','string'],'default':None}]}
schemaBad={**schema1,'fields':[{'name':'id','type':'int'}]}
def ver(n,s):return {'version':n,'content':{'content':json.dumps(s,separators=(',',':')),'contentType':'application/json'}}
def authenticate(user,password):
 op=opener(public,http.cookiejar.CookieJar()); verifier=secrets.token_urlsafe(48);state=secrets.token_urlsafe(24)
 challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
 query=urlencode({'client_id':'c5-registry-ui','redirect_uri':UI,'response_type':'code','scope':'openid','state':state,'code_challenge':challenge,'code_challenge_method':'S256'})
 s,b,_=req(op,'GET',ISSUER+'/protocol/openid-connect/auth?'+query)
 if s!=200:raise RuntimeError('oidc_login_page_'+str(s))
 p=LoginForm();p.feed(b.decode());u=urlparse(p.action or '')
 if u.scheme!='https' or u.netloc!=urlparse(SSO).netloc or not u.path.startswith('/realms/kaas-c5-poc/login-actions/'):raise RuntimeError('unsafe_login_action')
 s,b,h=req(op,'POST',p.action,urlencode({'username':user,'password':password,'credentialId':''}).encode(),{'Content-Type':'application/x-www-form-urlencoded'})
 loc=urlparse(h.get('Location',''));q=parse_qs(loc.query)
 if loc.netloc==urlparse(SSO).netloc and loc.path=='/realms/kaas-c5-poc/login-actions/required-action':
  action=q.get('execution',['unknown'])[0]
  if action not in ['UPDATE_PROFILE','VERIFY_PROFILE','UPDATE_PASSWORD','VERIFY_EMAIL','CONFIGURE_TOTP']:action='other'
  raise RuntimeError('required_action_'+action)
 if s not in [302,303] or (loc.scheme,loc.netloc,loc.path)!=(urlparse(UI).scheme,urlparse(UI).netloc,'/') or q.get('state')!=[state] or len(q.get('code',[]))!=1:raise RuntimeError('oidc_login_failed_'+str(s))
 s,b,_=req(op,'POST',ISSUER+'/protocol/openid-connect/token',urlencode({'grant_type':'authorization_code','client_id':'c5-registry-ui','redirect_uri':UI,'code':q['code'][0],'code_verifier':verifier}).encode(),{'Content-Type':'application/x-www-form-urlencoded'})
 if s!=200:raise RuntimeError('oidc_code_exchange_'+str(s))
 access=json.loads(b)['access_token'];claims=json.loads(base64.urlsafe_b64decode(access.split('.')[1]+'==='))
 roles=claims.get('realm_access',{}).get('roles',[]);aud=claims.get('aud',[]);aud=[aud] if isinstance(aud,str) else aud
 if claims.get('iss')!=ISSUER or 'c5-registry-api' not in aud:raise RuntimeError('token_claim_mismatch')
 return access,{'username':user,'registry_roles':[r for r in roles if r.startswith('sr-')],'audience_includes_api':True,'flow':'authorization_code_PKCE_S256','claim_check':'decoded sanity check; Registry independently validates bearer'}
try:
 identity=kg('/apis/user.openshift.io/v1/users/~')['metadata']['name'];record['identity']=identity
 if identity!='admin':raise RuntimeError('unexpected_owner')
 record['jobs_before']=jobs()
 k=kg('/apis/kafka.strimzi.io/v1beta2/namespaces/kaas-kafka/kafkas/kaas-dev')
 record['kafka_conditions']=k.get('status',{}).get('conditions',[])
 if not any(c['type']=='Ready' and c['status']=='True' for c in record['kafka_conditions']):raise RuntimeError('kafka_not_ready')
 sec=kg('/api/v1/namespaces/keycloak/secrets/kaas-c5-realm-bootstrap')['data'];record['authentication']=[]
 for who in ['admin','writer','reader','denied']:
  username='c5-'+who;password=base64.b64decode(sec[username+'-password']).decode()
  try:
   tokens[who],receipt=authenticate(username,password);record['authentication'].append(receipt)
  except RuntimeError as e:
   if who!='denied' or not str(e).startswith('required_action_'):raise
   record['authentication'].append({'username':username,'outcome':'BLOCKED','reason':str(e)});record['uncovered']=['no-role authenticated API permissions']
  password=''
 sec=None;save();print('Available PKCE logins completed',flush=True)
 global_before=case('global_rules_before','admin','GET','/admin/rules',[200])
 for who in ['admin','writer']:
  gid=run+'-'+who;gp='/groups/'+gid
  case(who+'_create_group',who,'POST','/groups',[200,201],{'groupId':gid,'description':'Disposable bounded C0 Registry validation'})
  groups.append(gp)
  path=gp+'/artifacts/schema';owned.append(path)
  case(who+'_create_artifact',who,'POST',gp+'/artifacts',[200,201],{'artifactId':'schema','artifactType':'AVRO','firstVersion':ver('1',schema1)})
 a,b=[p+'/artifacts/schema' for p in groups]
 for who in ['admin','writer','reader']:
  case(who+'_read_admin_artifact',who,'GET',a,[200])
  case(who+'_read_schema_content',who,'GET',a+'/versions/1/content',[200])
 if 'denied' in tokens:case('no_role_read_denied','denied','GET',a,[403])
 for who in ['reader','denied']:
  if who not in tokens:continue
  case(who+'_create_denied',who,'POST',groups[0]+'/artifacts',[403],{'artifactId':'forbidden-'+who,'artifactType':'AVRO','firstVersion':ver('1',schema1)})
  case(who+'_update_denied',who,'PUT',a,[403],{'description':'forbidden'})
  case(who+'_delete_denied',who,'DELETE',a,[403])
  case(who+'_rule_denied',who,'POST',a+'/rules',[403],{'ruleType':'VALIDITY','config':'FULL'})
 case('writer_cross_owner_update_denied','writer','PUT',a,[403],{'description':'forbidden'})
 case('writer_cross_owner_delete_denied','writer','DELETE',a,[403])
 case('writer_own_update','writer','PUT',b,[200,204],{'description':'writer lifecycle positive'})
 case('admin_override_writer_update','admin','PUT',b,[200,204],{'description':'admin override positive'})
 for rt,conf in [('VALIDITY','FULL'),('COMPATIBILITY','BACKWARD')]:
  case('writer_set_'+rt,'writer','POST',b+'/rules',[200,201,204],{'ruleType':rt,'config':conf})
 case('compatible_v2','writer','POST',b+'/versions',[200,201],ver('2',schema2))
 before=case('versions_before_rejections','admin','GET',b+'/versions',[200])
 content=case('content_v2','reader','GET',b+'/versions/2/content',[200])
 if json.loads(content)!=schema2:raise RuntimeError('schema_readback_mismatch')
 record['v2_content_sha256']=hashlib.sha256(content).hexdigest()
 case('incompatible_rejected','writer','POST',b+'/versions',[400],ver('3',schemaBad))
 case('invalid_avro_rejected','writer','POST',b+'/versions',[400],ver('4',{'type':'NOT_AVRO_TYPE'}))
 after=case('versions_after_rejections','admin','GET',b+'/versions',[200])
 if json.loads(before)!=json.loads(after):raise RuntimeError('versions_changed_after_rejection')
 afterContent=case('content_after_rejections','reader','GET',b+'/versions/2/content',[200])
 if content!=afterContent:raise RuntimeError('content_changed_after_rejection')
 case('writer_deprecate','writer','PUT',b+'/versions/2/state',[204],{'state':'DEPRECATED'})
 case('reader_read_deprecated','reader','GET',b+'/versions/2',[200])
 case('writer_reenable','writer','PUT',b+'/versions/2/state',[204],{'state':'ENABLED'})
 case('writer_delete_own','writer','DELETE',b,[204]);owned.remove(b)
 case('deleted_artifact_absent','admin','GET',b,[404])
 # Re-create a writer-owned object to exercise administrator delete override.
 case('writer_recreate','writer','POST',groups[1]+'/artifacts',[200,201],{'artifactId':'schema','artifactType':'AVRO','firstVersion':ver('1',schema1)});owned.append(b)
 case('admin_override_delete','admin','DELETE',b,[204]);owned.remove(b)
 case('admin_delete_own','admin','DELETE',a,[204]);owned.remove(a)
 case('admin_deleted_absent','admin','GET',a,[404])
 if json.loads(global_before)!=json.loads(case('global_rules_after','admin','GET','/admin/rules',[200])):raise RuntimeError('global_rule_list_changed')
 record['outcome']='PARTIAL_PASS_NO_ROLE_BLOCKED' if record.get('uncovered') else 'PASS_BOUNDED_SCOPE'
except Exception as e:
 import traceback
 traceback.print_tb(e.__traceback__)
 record['outcome']='INCOMPLETE_OR_FAIL';record['stop_reason']=str(e) if isinstance(e,RuntimeError) else type(e).__name__;print('STOP',record['stop_reason'],flush=True)
finally:
 # Cleanup only this run's recorded paths, even after a failed assertion.
 record['cleanup']=[]
 for path in reversed(groups+owned):
  try:
   s,_,_=call('admin','DELETE',path);record['cleanup'].append({'path':path,'status':s})
  except Exception as e:record['cleanup'].append({'path':path,'error_type':type(e).__name__})
 try:record['jobs_after']=jobs();record['jobs_unchanged']=record['jobs_before']==record['jobs_after']
 except Exception as e:record['jobs_after_error']=type(e).__name__
 record['http_requests']=count;record['elapsed_seconds']=round(time.monotonic()-start,2);record['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
 tokens.clear();token='';print(record['outcome'],flush=True)
