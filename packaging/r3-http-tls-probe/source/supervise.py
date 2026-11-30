"""Candidate: disabled by default. No import-time process/network operations.
One finite approved HCA OR HHOST sequence; no Kafka or credential capabilities.
"""
import hashlib,ipaddress,json,os,re,selectors,signal,subprocess,time
from pathlib import Path
ROOT=Path('/probe');OUT=Path('/evidence');ACTIVE=None
PHASES=('positive_before','negative','positive_after')
IMAGE='image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a'
BINARY='0174513d51947fb65aa17ae70f85fea19f7ed5a605aae0ca6d016d8e1cd94cc0'
class Stop(Exception):pass

def decode(raw):
 def unique(pairs):
  d={}
  for k,v in pairs:
   if k in d:raise Stop('DUPLICATE_JSON_KEY')
   d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(Stop('JSON_CONSTANT')))

def read(path,limit):
 with path.open('rb') as f:data=f.read(limit+1)
 if len(data)>limit:raise Stop('INPUT_SIZE')
 return data

def sha(data):return hashlib.sha256(data).hexdigest()

def pin(p):
 if not isinstance(p,dict) or set(p)!={'address','namespace','pod_name','pod_uid','service_name','service_uid','observed_epoch'}:raise Stop('BINDING_SHAPE')
 try:address=ipaddress.IPv4Address(p['address'])
 except (ValueError,TypeError):raise Stop('BINDING_ADDRESS') from None
 if str(address)!=p['address'] or not any(address in ipaddress.IPv4Network(n) for n in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):raise Stop('BINDING_ADDRESS')
 if p['namespace']!='kaas-demo' or p['service_name']!='kaas-r2-evidence':raise Stop('BINDING_SCOPE')
 for k in ['pod_uid','service_uid']:
  if not isinstance(p[k],str) or not re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',p[k]):raise Stop('BINDING_UID')
 if not isinstance(p['pod_name'],str) or not re.fullmatch(r'kaas-r2-evidence-[a-z0-9-]{1,80}',p['pod_name']):raise Stop('BINDING_POD')
 if type(p['observed_epoch']) is not int or not -5<=time.time()-p['observed_epoch']<=300:raise Stop('STALE_BINDING')
 return p

def kill(p):
 try:os.killpg(p.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 try:p.wait(timeout=.3)
 except subprocess.TimeoutExpired:pass
 # The leader can exit while a descendant retains pipes; always kill the group.
 try:os.killpg(p.pid,signal.SIGKILL)
 except ProcessLookupError:pass
 try:p.wait(timeout=1)
 except subprocess.TimeoutExpired:raise Stop('UNREAPED_CHILD') from None

def phase(kind,name,address,deadline):
 global ACTIVE
 env={'PATH':'/usr/local/bin:/usr/bin:/bin','HOME':'/tmp','LANG':'C.UTF-8','K6_NO_USAGE_REPORT':'true','K6_WEB_DASHBOARD':'false',
      'SSL_CERT_FILE':'/probe/wrong-ca.crt' if kind=='HCA' and name=='negative' else '/trust/service-ca.crt',
      'SSL_CERT_DIR':'/empty-roots','R3_HTTP_CASE':kind,'R3_HTTP_PHASE':name,'R3_HTTP_BACKEND':address}
 end=min(time.monotonic()+20,deadline-2)
 if end-time.monotonic()<3:raise Stop('DEADLINE')
 command=['/usr/local/bin/k6','run','--quiet','--no-summary','--no-thresholds','--log-format=raw','--no-color','/probe/http_phase.js']
 mask=signal.pthread_sigmask(signal.SIG_BLOCK,{signal.SIGINT,signal.SIGTERM})
 try:
  p=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,start_new_session=True);ACTIVE=p
 finally:signal.pthread_sigmask(signal.SIG_SETMASK,mask)
 streams=selectors.DefaultSelector();buffers={'out':bytearray(),'err':bytearray()}
 try:
  for stream,tag in [(p.stdout,'out'),(p.stderr,'err')]:
   os.set_blocking(stream.fileno(),False);streams.register(stream,selectors.EVENT_READ,tag)
  while streams.get_map():
   if time.monotonic()>=end:raise Stop('PHASE_DEADLINE')
   for key,_ in streams.select(timeout=.05):
    data=os.read(key.fileobj.fileno(),4096)
    if not data:streams.unregister(key.fileobj);continue
    buffers[key.data].extend(data)
    if len(buffers[key.data])>65536:raise Stop('CHILD_OUTPUT_LIMIT')
  code=p.wait(timeout=max(.01,end-time.monotonic()));events=[]
  for value in buffers.values():
   for line in value.splitlines():
    try:event=decode(line)
    except (ValueError,UnicodeError,Stop):continue
    if isinstance(event,dict) and event.get('schema')=='kaas-r3-http-tls-phase/v1':events.append(event)
  if len(events)!=1:raise Stop('PHASE_RESULT_CARDINALITY')
  e=events[0]
  if set(e)!={'schema','phase','case','outcome','http_client_invocations','status','error_code','peer_ip','tls_version','Kafka_requests','credential_headers'}:raise Stop('PHASE_SCHEMA')
  if e['phase']!=name or e['case']!=kind:raise Stop('PHASE_IDENTITY')
  for k,v in [('http_client_invocations',1),('Kafka_requests',0),('credential_headers',0)]:
   if type(e[k]) is not int or e[k]!=v:raise Stop('PHASE_ACCOUNTING')
  if type(e['status']) is not int or type(e['error_code']) is not int:raise Stop('PHASE_CODES')
  if e['peer_ip'] not in ['',address] or e['tls_version'] not in ['', 'tls1.2','tls1.3']:raise Stop('PHASE_PEER_OR_VERSION')
  allowed={'HTTP_TLS_OK':(404,1404),'X509_UNKNOWN_AUTHORITY':(0,1310),'X509_HOSTNAME_MISMATCH':(0,1311)}
  if code!=0 or e['outcome'] not in allowed or allowed[e['outcome']]!=(e['status'],e['error_code']) or time.monotonic()>=end:raise Stop('PHASE_RESULT_OR_EXIT')
  if e['outcome']=='HTTP_TLS_OK' and (e['peer_ip']!=address or not e['tls_version']):raise Stop('POSITIVE_PEER_MISSING')
  return e
 except BaseException:
  kill(p);raise
 finally:
  ACTIVE=None;streams.close()
  for stream in [p.stdout,p.stderr]:stream.close()
  for value in buffers.values():value[:]=b''

def emit(record,code,deadline):
 data=(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n').encode()
 if len(data)>3072:raise Stop('RESULT_SIZE')
 temp=OUT/'.result.partial';fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 os.replace(temp,OUT/'result.json');fd=os.open(OUT,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
 fd=os.open(OUT/'termination.json',os.O_WRONLY|os.O_TRUNC|os.O_NOFOLLOW)
 with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 if code==0 and time.monotonic()>=deadline:raise Stop('FINAL_DEADLINE')
 print(data.decode(),end='',flush=True);return code

def main():
 start=time.monotonic();deadline=start+90;r={'schema':'kaas-r3-http-tls-result/v1','status':'INCONCLUSIVE','reason':'DISABLED','events':[], 'Kafka_requests':0,'topic_value_bytes':0,'credential_headers':0,'phase_start_attempted':False};code=100
 try:
  raw=read(ROOT/'profile.json',16384);p=decode(raw)
  if p.get('execution_enabled') is not True or p.get('deployment_enabled') is not True:raise Stop('DISABLED')
  approval=os.environ.get('R3_HTTP_APPROVED_PROFILE_SHA256','')
  if not re.fullmatch(r'[0-9a-f]{64}',approval) or sha(raw)!=approval:raise Stop('APPROVAL')
  if p.get('case') not in ['R3-02-HCA','R3-02-HHOST'] or p.get('deletion_enabled') is not False or p.get('external_notifications_enabled') is not False or p.get('protected_jobs_suspended') is not True:raise Stop('SCOPE')
  if p.get('runtime_image_reference')!=IMAGE or p.get('binary_sha256')!=BINARY:raise Stop('RUNTIME_PIN')
  if not isinstance(p.get('source_resource_commit'),str) or not re.fullmatch(r'[0-9a-f]{40}',p['source_resource_commit']) or not isinstance(p.get('authorization_reference'),str) or not p['authorization_reference']:raise Stop('AUTHORITY')
  if not isinstance(p.get('run_id'),str) or not re.fullmatch(r'r3-h(?:ca|host)-[a-z0-9-]{1,40}',p['run_id']):raise Stop('RUN_ID')
  a,b=p.get('window_start_epoch'),p.get('window_end_epoch')
  if type(a)is not int or type(b)is not int or not a<=time.time()<b or not 0<b-a<=600:raise Stop('WINDOW')
  deadline=min(deadline,start+b-time.time());binding=pin(p.get('backend_pin'))
  lock_raw=read(ROOT/'source-lock.json',16384);lock=decode(lock_raw)
  if set(lock.get('files',{}))!={'http_phase.js','supervise.py','wrong-ca.crt'}:raise Stop('SOURCE_LOCK_SHAPE')
  for name,expected in lock['files'].items():
   if sha(read(ROOT/name,131072))!=expected:raise Stop('SOURCE_DRIFT')
  if sha(read(Path('/usr/local/bin/k6'),100000000))!=BINARY:raise Stop('BINARY_DRIFT')
  ca=read(Path('/trust/service-ca.crt'),131072);wrong=read(ROOT/'wrong-ca.crt',131072)
  if not isinstance(p.get('service_ca_sha256'),str) or sha(ca)!=p['service_ca_sha256'] or ca==wrong or b'-----BEGIN CERTIFICATE-----' not in ca or any(Path('/empty-roots').iterdir()):raise Stop('TRUST_DRIFT')
  r.update(case=p['case'],run_id=p['run_id'],source_resource_commit=p['source_resource_commit'],profile_sha256=approval,source_lock_sha256=sha(lock_raw),backend_pin=binding)
  kind=p['case'][6:]
  for name in PHASES:
   pin(binding)
   if read(Path('/trust/service-ca.crt'),131072)!=ca:raise Stop('TRUST_CHANGED')
   r['phase_start_attempted']=True;e=phase(kind,name,binding['address'],deadline);r['events'].append(e)
   want=('X509_UNKNOWN_AUTHORITY' if kind=='HCA' else 'X509_HOSTNAME_MISMATCH') if name=='negative' else 'HTTP_TLS_OK'
   if e['outcome']!=want:
    if name=='negative' and e['outcome']=='HTTP_TLS_OK':r['status']='FAIL'
    raise Stop('UNEXPECTED_SUCCESS_OR_WRONG_LAYER')
  if time.monotonic()>=deadline:raise Stop('DEADLINE')
  r.update(status='HTTP_TLS_BOUNDARY_OBSERVED',reason='PAIRED_CONTROLS_AND_TYPED_REJECTION');code=0
 except Stop as e:r['reason']=e.args[0]
 except Exception:r['reason']='LOCAL_OR_UNCLASSIFIED_ERROR'
 r['elapsed_ms']=round((time.monotonic()-start)*1000)
 if code==0 and time.monotonic()>=deadline:r.update(status='INCONCLUSIVE',reason='FINAL_DEADLINE');code=101
 return emit(r,code,deadline)

def stop(signum,frame):
 if ACTIVE is not None:kill(ACTIVE)
 raise Stop('EXTERNAL_STOP')
if __name__=='__main__':
 signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
 try:code=main()
 except BaseException:
  print('{"schema":"kaas-r3-http-tls-result/v1","status":"INCONCLUSIVE","reason":"FINALIZATION_OR_STOP"}',flush=True);code=101
 raise SystemExit(code)
