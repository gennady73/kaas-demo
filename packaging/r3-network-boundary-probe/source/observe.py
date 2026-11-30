"""Candidate: one bounded TCP connect, no application bytes, no Kubernetes API.
A failed connection is an observation, NEVER sufficient isolation qualification.
"""
import errno,hashlib,ipaddress,json,os,re,signal,socket,time
from pathlib import Path
ROOT=Path('/probe');OUT=Path('/evidence');SOCKET=None
IMAGE='image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a'
class Stop(Exception):pass

def strict(raw):
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise Stop('DUPLICATE_KEY')
   d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(Stop('JSON_CONSTANT')))

def read(p,limit):
 with p.open('rb') as f:r=f.read(limit+1)
 if len(r)>limit:raise Stop('INPUT_SIZE')
 return r

def check(p,approval):
 if p.get('execution_enabled') is not True or p.get('deployment_enabled') is not True:raise Stop('DISABLED')
 if not re.fullmatch(r'[a-f0-9]{64}',approval):raise Stop('APPROVAL')
 if p.get('runtime_image_reference')!=IMAGE:raise Stop('IMAGE_PIN')
 if p.get('case') not in ['R3-02-NET-K','R3-02-NET-H'] or p.get('role') not in ['positive_before','negative','positive_after']:raise Stop('SCOPE')
 if p.get('deletion_enabled') is not False or p.get('external_notifications_enabled') is not False or p.get('protected_jobs_suspended') is not True:raise Stop('SCOPE')
 if not isinstance(p.get('source_resource_commit'),str) or not re.fullmatch(r'[a-f0-9]{40}',p['source_resource_commit']) or not isinstance(p.get('authorization_reference'),str) or not p['authorization_reference']:raise Stop('AUTHORITY')
 if not isinstance(p.get('run_id'),str) or not re.fullmatch(r'r3-net-[kh]-[a-z0-9-]{1,40}',p['run_id']):raise Stop('RUN_ID')
 a,b=p.get('window_start_epoch'),p.get('window_end_epoch')
 if type(a)is not int or type(b)is not int or not a<=time.time()<b or not 0<b-a<=600:raise Stop('WINDOW')
 t=p.get('target_pin')
 if not isinstance(t,dict) or set(t)!={'address','port','namespace','pod_name','pod_uid','service_uid','observed_epoch'}:raise Stop('PIN_SHAPE')
 try:address=ipaddress.IPv4Address(t['address'])
 except (ValueError,TypeError):raise Stop('ADDRESS') from None
 if str(address)!=t['address'] or not any(address in ipaddress.IPv4Network(n) for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):raise Stop('ADDRESS')
 expected=('kaas-kafka',9093,'kaas-dev-dual-role-') if p['case']=='R3-02-NET-K' else ('kaas-demo',8443,'kaas-r2-evidence-')
 if t['namespace']!=expected[0] or type(t['port'])is not int or t['port']!=expected[1] or not isinstance(t['pod_name'],str) or not t['pod_name'].startswith(expected[2]):raise Stop('TARGET_SCOPE')
 for key in ['pod_uid','service_uid']:
  if not isinstance(t[key],str) or not re.fullmatch(r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}',t[key]):raise Stop('TARGET_UID')
 if type(t['observed_epoch'])is not int or not -5<=time.time()-t['observed_epoch']<=300:raise Stop('STALE_TARGET')
 ns=os.environ.get('R3_NET_POD_NAMESPACE','');uid=os.environ.get('R3_NET_POD_UID','')
 expected_ns='kaas-r3-negative-peer' if p['case']=='R3-02-NET-K' and p['role']=='negative' else 'kaas-demo'
 if ns!=expected_ns or not re.fullmatch(r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}',uid):raise Stop('SOURCE_IDENTITY')
 return t,ns,uid,min(5,b-time.time()-1)

def main():
 global SOCKET
 started=time.monotonic();r={'schema':'kaas-r3-network-observation/v1','status':'INCONCLUSIVE','reason':'DISABLED','connect_start_attempts':0,'application_write_calls':0,'Kafka_requests':0,'HTTP_requests':0,'topic_value_bytes':0,'credential_mounts':0,'qualification':'NOT_ESTABLISHED'};code=21
 try:
  raw=read(ROOT/'profile.json',16384);p=strict(raw);approval=os.environ.get('R3_NET_APPROVED_PROFILE_SHA256','')
  if hashlib.sha256(raw).hexdigest()!=approval:raise Stop('APPROVAL')
  t,ns,uid,seconds=check(p,approval)
  if seconds<1:raise Stop('WINDOW_TOO_SHORT')
  lock_raw=read(ROOT/'source-lock.json',8192);lock=strict(lock_raw)
  if set(lock.get('files',{}))!={'observe.py'} or hashlib.sha256(read(ROOT/'observe.py',65536)).hexdigest()!=lock['files']['observe.py']:raise Stop('SOURCE_DRIFT')
  r.update(case=p['case'],role=p['role'],run_id=p['run_id'],source_resource_commit=p['source_resource_commit'],profile_sha256=approval,source_lock_sha256=hashlib.sha256(lock_raw).hexdigest(),source_namespace=ns,source_pod_uid=uid,target_pin=t)
  SOCKET=socket.socket(socket.AF_INET,socket.SOCK_STREAM);SOCKET.settimeout(seconds)
  r['connect_start_attempts']=1
  try:
   SOCKET.connect((t['address'],t['port']));outcome='CONNECTED'
  except socket.timeout:outcome='TIMEOUT'
  except OSError as e:outcome={errno.ECONNREFUSED:'REFUSED',errno.ENETUNREACH:'NETWORK_UNREACHABLE',errno.EHOSTUNREACH:'HOST_UNREACHABLE',errno.EACCES:'LOCAL_PERMISSION_DENIED'}.get(e.errno,'OTHER_TRANSPORT_ERROR')
  r['transport_outcome']=outcome
  if p['role']=='negative' and outcome=='CONNECTED':r.update(status='FAIL',reason='FORBIDDEN_SOURCE_CONNECTED');code=20
  elif p['role']!='negative' and outcome!='CONNECTED':r.update(status='INCONCLUSIVE',reason='PERMITTED_CONTROL_FAILED')
  elif outcome in ['CONNECTED','TIMEOUT','REFUSED']:r.update(status='OBSERVATION_COMPLETE_NOT_QUALIFICATION',reason='REQUIRES_POLICY_SOURCE_ROUTE_AND_DATAPLANE_JOIN');code=0
  else:r.update(status='INCONCLUSIVE',reason='WRONG_OR_UNCLASSIFIED_FAILURE_LAYER')
 except Stop as e:r['reason']=e.args[0]
 except Exception:r['reason']='LOCAL_OR_UNCLASSIFIED_ERROR'
 finally:
  if SOCKET is not None:SOCKET.close();SOCKET=None
 r['elapsed_ms']=round((time.monotonic()-started)*1000)
 if r['elapsed_ms']>=12000:r.update(status='INCONCLUSIVE',reason='CLIENT_DEADLINE');code=21
 data=(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n').encode()
 if len(data)>3072:raise Stop('RESULT_SIZE')
 fd=os.open(OUT/'result.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as f:f.write(data);f.flush();os.fsync(f.fileno())
 fd=os.open(OUT/'termination.json',os.O_WRONLY|os.O_TRUNC|os.O_NOFOLLOW)
 with os.fdopen(fd,'wb')as f:f.write(data);f.flush();os.fsync(f.fileno())
 if time.monotonic()-started>=12:raise Stop('FINAL_DEADLINE')
 print(data.decode(),end='',flush=True);return code

def stop(signum,frame):
 if SOCKET is not None:SOCKET.close()
 raise Stop('EXTERNAL_STOP')
if __name__=='__main__':
 signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
 try:code=main()
 except BaseException:
  print('{"schema":"kaas-r3-network-observation/v1","status":"INCONCLUSIVE","reason":"STOP_OR_FINALIZATION","qualification":"NOT_ESTABLISHED"}',flush=True);code=21
 raise SystemExit(code)
