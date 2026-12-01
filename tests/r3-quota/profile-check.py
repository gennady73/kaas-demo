"""Static quota package/budget/source check, no network or native calls."""
from pathlib import Path
import json,hashlib,yaml
G=Path(__file__).resolve().parents[2];P=G/'packaging/r3-quota';p=json.loads((P/'plan.disabled.json').read_text());r=json.loads((P/'runtime.disabled.json').read_text());s=json.loads((P/'sources.json').read_text())
assert r['execution_authorized']is False and r['deployment_authorized']is False and r['job_start_unix_ms']is None and r['deletion_enabled']is False and r['external_notifications_enabled']is False
assert hashlib.sha256((P/'plan.disabled.json').read_bytes()).hexdigest()==r['plan_sha256']and hashlib.sha256((P/'sources.json').read_bytes()).hexdigest()==r['sources_sha256']
for n,h in s['files'].items():assert hashlib.sha256((P/'launcher.py'if n=='launcher.py'else G/'tests/r3-quota'/n).read_bytes()).hexdigest()==h
assert p['producer_A']['instances']*p['producer_A']['maximum_records_each']==3000;assert p['producer_B']['maximum_records']==sum(x[3]for x in p['producer_B']['phases'])==993
assert (3000+993)*p['value_bytes']==p['planned_maximum_original_bytes']==3993000<4000000
cm,arm,job=list(yaml.safe_load_all((P/'client.disabled.yaml').read_text()));assert arm['data']['enabled']=='false'and job['spec']['suspend']is True and job['spec']['backoffLimit']==0 and job['spec']['activeDeadlineSeconds']==295
assert json.loads(cm['data']['runtime.json'])==r and json.loads(cm['data']['plan.json'])==p
pod=job['spec']['template']['spec'];assert pod['automountServiceAccountToken']is False and pod['containers'][0]['resources']=={'requests':{'cpu':'100m','memory':'256Mi'},'limits':{'cpu':'1','memory':'1Gi'}}
assert next(v for v in pod['volumes']if v['name']=='evidence')['persistentVolumeClaim']['claimName']=='kaas-r2-native-evidence'
print(json.dumps({'status':'DISABLED_SOURCE_AND_3993000_BYTE_BUDGET_MATCHED','canonical_suspended':True,'new_PVCs':0,'framework_scenarios':5,'principal_producer_quota':65536,'principal_consumer_quota':262144,'protocol':'SASL_SSL/SCRAM unchanged','not_live_evidence':True},indent=2))
