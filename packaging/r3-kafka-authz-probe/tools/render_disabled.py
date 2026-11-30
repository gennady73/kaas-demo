"""Render disabled candidate files only; does not compile, test, deploy or certify evidence."""
from pathlib import Path
import copy,hashlib,json,yaml
G=Path(__file__).resolve().parents[3];B=G/'packaging/r3-kafka-authz-probe'
def out(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out(B/'source/source-lock.json',{'schema':'kaas-r3-authz-source-lock/v1','files':{f:sha(B/'source'/f) for f in ['KafkaAuthorizationProbe.java','run_probe.py','log4j2.properties']}})
template=list(yaml.safe_load_all((G/'packaging/r3-kafka-tls-probe/disabled/resources-kca.yaml.disabled').read_text()))
image='image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r2-runner-05a3f2d@sha256:41f328c85ee3d3e9d8834ce12e516b5ef52506067117b1c4f1145511b493998a'
for case in ['META','ADMIN']:
 name='kaas-r3-'+case.lower()+'-v1-r1';label={'kaas.example.com/r3-probe':case.lower()+'-v1-r1'}
 profile={'schema':'kaas-r3-authz-profile/v1','status':'FIRST_PROTOCOL_AND_SUPERVISOR_CHECKS_PASS_LIVE_DISABLED','case':'R3-02-'+case,'run_id':None,'execution_enabled':False,'deployment_enabled':False,'deletion_enabled':False,'external_notifications_enabled':False,'protected_jobs_suspended':True,'source_resource_commit':None,'authorization_reference':None,'window_start_epoch':None,'window_end_epoch':None,'backend_pin':None,'cluster_ca_sha256':None,'observer_provisioned_and_approved':False,'runtime_image_reference':image,'expected_sdk_jar_sha256':'5f13fa84c366c1b20388aadfea9b0539654563bc90bcacd2515c849e8d37e669','fixed_scope':{'principal':'kaas-sbx-a-producer','own_topic':'kaas-sbx-a-events','foreign_topic':'kaas-sbx-b-events','observer_proposed':'kaas-r3-config-observer' if case=='ADMIN' else None,'DescribeConfigs_keys':['retention.ms'] if case=='ADMIN' else [],'allow_auto_topic_creation':False,'Produce':False,'Fetch':False,'mutating_Admin_APIs':False},'bounds':{'client_seconds':90,'phase_seconds':20,'Job_seconds':120,'cold_phase_processes':3,'RPC_start_attempts_max':12 if case=='META' else 13,'application_retries':0,'negative_invocations':1,'topic_value_bytes':0}}
 out(B/f'disabled/profile-{case.lower()}.disabled.json',profile)
 ds=copy.deepcopy(template)
 for d in ds:
  d['metadata']={'name':name+'-disabled' if d['kind']=='ConfigMap' else name,'namespace':'kaas-demo','labels':label,'annotations':{'kaas.example.com/activation':'disabled-candidate-compile-only'}}
  if d['kind']=='ServiceAccount':d['automountServiceAccountToken']=False
  if d['kind']=='ConfigMap':d['data']={f:(B/'source'/f).read_text() for f in ['KafkaAuthorizationProbe.java','run_probe.py','log4j2.properties','source-lock.json']};d['data']['profile.json']=json.dumps(profile,indent=2)+'\n';d['immutable']=True
  if d['kind']=='NetworkPolicy':d['spec']={'podSelector':{'matchLabels':label},'policyTypes':['Egress'],'egress':[{'to':[{'namespaceSelector':{'matchLabels':{'kubernetes.io/metadata.name':'kaas-kafka'}},'podSelector':{'matchLabels':{'strimzi.io/name':'kaas-dev-kafka'}}}],'ports':[{'protocol':'TCP','port':9093}]}]}
  if d['kind']=='Job':
   d['spec']['suspend']=True;d['spec']['activeDeadlineSeconds']=120;d['spec']['backoffLimit']=0;t=d['spec']['template'];t['metadata']['labels']=label;s=t['spec'];s['serviceAccountName']=name
   c=s['containers'][0];c['name']='authz-probe';c['image']=image;c['command']=['timeout','--signal=TERM','--kill-after=2s','90s','python3','-I','/probe/run_probe.py'];c['env']=[{'name':'R3_AUTHZ_APPROVED_PROFILE_SHA256','value':''},{'name':'PYTHONDONTWRITEBYTECODE','value':'1'},{'name':'PYTHONUNBUFFERED','value':'1'},{'name':'HOME','value':'/tmp'}]
   c['volumeMounts']=[{'name':'source','mountPath':'/probe','readOnly':True},{'name':'cluster-ca','mountPath':'/credentials/cluster-ca','readOnly':True},{'name':'tenant','mountPath':'/credentials/tenant','readOnly':True},{'name':'tmp','mountPath':'/tmp'},{'name':'evidence','mountPath':'/evidence'}]
   s['volumes']=[{'name':'source','configMap':{'name':name+'-disabled','defaultMode':292}},{'name':'cluster-ca','configMap':{'name':'kaas-r2-cluster-ca','items':[{'key':'ca.crt','path':'ca.crt'}],'defaultMode':292}},{'name':'tenant','secret':{'secretName':'kaas-sbx-a-producer','items':[{'key':'password','path':'password'}],'defaultMode':288}},{'name':'tmp','emptyDir':{'medium':'Memory','sizeLimit':'64Mi'}},{'name':'evidence','emptyDir':{'medium':'Memory','sizeLimit':'1Mi'}}]
   if case=='ADMIN':s['volumes'].append({'name':'observer','secret':{'secretName':'kaas-r3-config-observer','items':[{'key':'password','path':'password'}],'defaultMode':288}});c['volumeMounts'].append({'name':'observer','mountPath':'/credentials/observer','readOnly':True})
 (B/f'disabled/resources-{case.lower()}.yaml.disabled').write_text(yaml.safe_dump_all(ds,sort_keys=False))
observer={'apiVersion':'kafka.strimzi.io/v1','kind':'KafkaUser','metadata':{'name':'kaas-r3-config-observer','namespace':'kaas-kafka','labels':{'strimzi.io/cluster':'kaas-dev','kaas.example.com/purpose':'r3-read-only-observer'},'annotations':{'kaas.example.com/activation':'proposal-disabled-not-connected-to-GitOps'}},'spec':{'authentication':{'type':'scram-sha-512'},'authorization':{'type':'simple','acls':[{'resource':{'type':'topic','name':'kaas-sbx-a-events','patternType':'literal'},'operations':['Describe','DescribeConfigs']} ]}}}
(B/'disabled/proposed-observer-user.yaml.disabled').write_text(yaml.safe_dump(observer,sort_keys=False))
