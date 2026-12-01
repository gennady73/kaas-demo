"""Render disabled files only. No compilation, tests, deployment or evidence certification."""
from pathlib import Path
import json,hashlib,yaml,copy,subprocess
G=Path(__file__).resolve().parents[3];B=G/'packaging/r3-http-tls-probe'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def out(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
out(B/'source/source-lock.json',{'schema':'kaas-r3-http-tls-source-lock/v1','files':{f:sha(B/'source'/f) for f in ['http_phase.js','supervise.py','wrong-ca.crt']}})
template=list(yaml.safe_load_all((G/'packaging/r3-kafka-tls-probe/disabled/resources-kca.yaml.disabled').read_text()))
image='image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a'
for case in ['HCA','HHOST']:
 name='kaas-r3-'+case.lower()+'-v1-r1';label={'kaas.example.com/r3-probe':case.lower()+'-v1-r1'}
 profile={'schema':'kaas-r3-http-tls-profile/v1','status':'TWO_FAILED_CASES_CORRECTION_PASS_OFFLINE_LIVE_DISABLED','case':'R3-02-'+case,'run_id':None,'execution_enabled':False,'deployment_enabled':False,'deletion_enabled':False,'external_notifications_enabled':False,'protected_jobs_suspended':True,'source_resource_commit':None,'authorization_reference':None,'window_start_epoch':None,'window_end_epoch':None,'backend_pin':None,'service_ca_sha256':None,'runtime_image_reference':image,'binary_sha256':'0174513d51947fb65aa17ae70f85fea19f7ed5a605aae0ca6d016d8e1cd94cc0','bounds':{'client_seconds':90,'phase_seconds':20,'Job_seconds':120,'cold_phase_processes':3,'HTTP_GET_invocations_max':3,'application_retries':0,'negative_invocations':1,'Kafka_requests':0,'topic_value_bytes':0,'credential_headers':0},'observed_contract':{'client_stack':'k6/http v1.7.1 / Go1.26.4','method':'GET','path':'/__kaas_r3_tls_probe__','positive_status':404,'positive_error_code':1404,'positive_TLS':True,'positive_name':'kaas-r2-evidence.kaas-demo.svc','wrong_name':'kaas-r3-sink-name-mismatch.invalid','positive_CA':'/trust/service-ca.crt','wrong_CA':'/probe/wrong-ca.crt','SSL_CERT_DIR':'/empty-roots','no_trust_bypass':True}}
 out(B/f'disabled/profile-{case.lower()}.disabled.json',profile)
 ds=copy.deepcopy(template)
 for d in ds:
  d['metadata']={'name':name+'-disabled' if d['kind']=='ConfigMap' else name,'namespace':'kaas-demo','labels':label,'annotations':{'kaas.example.com/activation':'disabled-candidate-two-selected-cases-pass-no-live-qualification'}}
  if d['kind']=='ServiceAccount':d['automountServiceAccountToken']=False
  if d['kind']=='ConfigMap':d['data']={f:(B/'source'/f).read_text() for f in ['http_phase.js','supervise.py','source-lock.json','wrong-ca.crt']};d['data']['profile.json']=json.dumps(profile,indent=2)+'\n';d['immutable']=True
  if d['kind']=='NetworkPolicy':d['spec']={'podSelector':{'matchLabels':label},'policyTypes':['Egress'],'egress':[{'to':[{'podSelector':{'matchLabels':{'kaas.example.com/r2-component':'evidence'}}}],'ports':[{'protocol':'TCP','port':8443}]}]}
  if d['kind']=='Job':
   d['spec']['suspend']=True;d['spec']['activeDeadlineSeconds']=120;d['spec']['backoffLimit']=0
   t=d['spec']['template'];t['metadata']['labels']={**label,'kaas.example.com/r2-evidence-owner':'true'};s=t['spec'];s['serviceAccountName']=name
   c=s['containers'][0];c['name']='http-tls-probe';c['image']=image;c['command']=['timeout','--signal=TERM','--kill-after=2s','90s','python3','-I','/probe/supervise.py'];c['env']=[{'name':'R3_HTTP_APPROVED_PROFILE_SHA256','value':''},{'name':'PYTHONDONTWRITEBYTECODE','value':'1'},{'name':'PYTHONUNBUFFERED','value':'1'},{'name':'HOME','value':'/tmp'}]
   c['volumeMounts']=[{'name':'source','mountPath':'/probe','readOnly':True},{'name':'service-ca','mountPath':'/trust','readOnly':True},{'name':'empty-roots','mountPath':'/empty-roots','readOnly':True},{'name':'tmp','mountPath':'/tmp'},{'name':'evidence','mountPath':'/evidence'}]
   s['volumes']=[{'name':'source','configMap':{'name':name+'-disabled','defaultMode':292}},{'name':'service-ca','configMap':{'name':'kaas-r2-sink-trust','items':[{'key':'service-ca.crt','path':'service-ca.crt'}],'defaultMode':292}},{'name':'empty-roots','emptyDir':{'medium':'Memory','sizeLimit':'1Mi'}},{'name':'tmp','emptyDir':{'medium':'Memory','sizeLimit':'64Mi'}},{'name':'evidence','emptyDir':{'medium':'Memory','sizeLimit':'1Mi'}}]
 (B/f'disabled/resources-{case.lower()}.yaml.disabled').write_text(yaml.safe_dump_all(ds,sort_keys=False))
