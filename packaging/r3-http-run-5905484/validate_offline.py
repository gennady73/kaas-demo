"""Static files only: no imported supervisor, process creation, sockets, API or test execution."""
from pathlib import Path
import hashlib,json,re
import yaml
P=Path(__file__).resolve().parent;G=P.parents[1];B=G/'packaging/r3-http-tls-probe'
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 plan=load(P/'plan.disabled.json');assert all(plan[k] is False for k in ['execution_enabled','deployment_enabled','deletion_enabled','external_notifications_enabled','registration_enabled'])
 assert all(plan[k] is None for k in ['source_package_publication_commit','authorization_reference','window_start_epoch','window_end_epoch','backend_pin','service_ca_sha256'])
 assert plan['runtime_source_commit']=='5905484708f8e2bef22cb7754dd129e85eda4d0c' and plan['automatic_follow_on'] is False and len(set(plan['protected_Jobs']))==10
 lock=load(B/'source/source-lock.json');assert set(lock['files'])=={'http_phase.js','supervise.py','wrong-ca.crt'}
 for n,h in plan['runtime_source_sha256'].items():assert sha(B/'source'/n)==h
 for n,h in lock['files'].items():assert sha(B/'source'/n)==h
 result=load(B/'evidence/correction-two-case-2026-12-01/result.json');assert result['status']=='PASS' and result['tests']==2 and result['errors']==0 and result['failures']==0 and result['selected_failed_HTTP_only'] is True and result['completed_HTTP_guard_cases_repeated'] is False
 assert result['sandbox_requests']==0 and result['Kafka_requests']==0
 assert [o['case']for o in result['observations']]==['HCA','HHOST']
 for o in result['observations']:
  assert [e['outcome']for e in o['events']]==['HTTP_TLS_OK','X509_UNKNOWN_AUTHORITY'if o['case']=='HCA'else'X509_HOSTNAME_MISMATCH','HTTP_TLS_OK']
  assert o['HTTP_requests_received']==2 and o['negative_HTTP_requests_received']==0
  assert all(e['status']==404 and e['error_code']==1404 and e['tls_version']and e['peer_ip']=='127.0.0.1'for e in [o['events'][0],o['events'][2]])
 for case in ['hca','hhost']:
  profile=load(P/f'disabled/profile-{case}.disabled.json')
  assert all(profile[k]is False for k in ['execution_enabled','deployment_enabled','deletion_enabled','external_notifications_enabled'])
  assert all(profile[k]is None for k in ['run_id','source_resource_commit','authorization_reference','window_start_epoch','window_end_epoch','backend_pin','service_ca_sha256'])
  assert profile['observed_contract']['positive_error_code']==1404
  name='kaas-r3-'+case+'-v1-r1'
  docs=list(yaml.safe_load_all((P/f'disabled/resources-{case}.yaml.disabled').read_text()));assert [d['kind']for d in docs]==['ServiceAccount','ConfigMap','NetworkPolicy','Job']
  sa,cm,np,j=docs;assert all(d['metadata']['namespace']=='kaas-demo'for d in docs)
  assert sa['automountServiceAccountToken']is False and cm['immutable']is True
  for n in ['http_phase.js','supervise.py','source-lock.json','wrong-ca.crt']:assert cm['data'][n]==(B/'source'/n).read_text()
  assert json.loads(cm['data']['profile.json'])==profile
  assert np['spec']['policyTypes']==['Egress'] and np['spec']['egress']==[{'to':[{'podSelector':{'matchLabels':{'kaas.example.com/r2-component':'evidence'}}}],'ports':[{'protocol':'TCP','port':8443}]}]
  assert j['metadata']['name']==name and j['spec']['suspend']is True and j['spec']['backoffLimit']==0 and j['spec']['activeDeadlineSeconds']==120 and j['spec']['parallelism']==j['spec']['completions']==1
  pod=j['spec']['template']['spec'];c=pod['containers'][0]
  assert pod['automountServiceAccountToken']is False and pod['restartPolicy']=='Never' and pod['hostNetwork']is False
  assert c['image']==profile['runtime_image_reference'] and c['resources']=={'requests':{'cpu':'100m','memory':'256Mi'},'limits':{'cpu':'500m','memory':'512Mi'}}
  assert c['command']==['timeout','--signal=TERM','--kill-after=2s','90s','python3','-I','/probe/supervise.py']
  assert next(e['value']for e in c['env']if e['name']=='R3_HTTP_APPROVED_PROFILE_SHA256')==''
  assert not any('secret'in v or 'persistentVolumeClaim'in v or 'projected'in v or 'hostPath'in v for v in pod['volumes'])
  assert next(v['configMap']['name']for v in pod['volumes']if v['name']=='service-ca')=='kaas-r2-sink-trust'
  assert (P/f'disabled/resources-{case}.yaml.disabled').read_bytes()==(B/f'disabled/resources-{case}.yaml.disabled').read_bytes()
 # No existing deploy entrypoint may reference the disconnected run or candidate package.
 for root in ['environments','gitops']:
  for f in (G/root).rglob('*'):
   if f.is_file()and f.suffix in ['.yaml','.yml','.json']:
    assert P.name not in f.read_text() and 'packaging/r3-http-tls-probe'not in f.read_text(),str(f)
 record=load(P/'execution-stop-evidence.disabled.json');assert record['outcome']=='NOT_RUN'and record['start_attempts']==0 and record['retries']==0 and record['custody']['automatic_deletion']is False
 for base in [P,B/'evidence/correction-two-case-2026-12-01']:
  for f in base.rglob('*'):
   if f.is_file():assert not re.search(rb'sha256~[A-Za-z0-9_-]{15,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}',f.read_bytes()),str(f)
 return {'status':'PASS_STATIC_PACKAGE_VALIDATION','behavioral_tests_executed_by_validator':0,'loopback_requests_by_validator':0,'cluster_requests':0,'Kafka_requests':0,'runtime_source_files_verified':4,'disabled_case_bundles_verified':2,'protected_Jobs_listed_not_live_queried':10,'runtime_source_unchanged':True,'entrypoints_disconnected':True,'fresh_live_readiness':'PENDING_NOT_EXECUTED','deployment_enabled':False,'execution_enabled':False,'deletion_enabled':False,'external_notifications_enabled':False}
if __name__=='__main__':print(json.dumps(check(),indent=2))
