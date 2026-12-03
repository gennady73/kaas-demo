"""Verify the local reference export and render, without contacting OpenShift."""
from pathlib import Path
import collections,hashlib,json,subprocess,yaml
ROOT=Path(__file__).resolve().parent
catalog=json.loads((ROOT/'resource-catalog.json').read_text());assert catalog['deployment_enabled']is False and catalog['automatic_sync_enabled']is False
raw=subprocess.check_output(['oc','kustomize',str(ROOT/'sandbox-service')]);docs=list(yaml.safe_load_all(raw));expected={(x['kind'],x['namespace'],x['name']):x for x in catalog['resources']}
assert len(docs)==len(expected)==26
for d in docs:
    assert d['kind']not in ['Job','CronJob','Secret','Build','BuildConfig','Application','KeycloakRealmImport','Pod']
    k=(d['kind'],d['metadata'].get('namespace'),d['metadata']['name']);assert k in expected and hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()==expected[k]['semantic_sha256']
    assert 'smoke'not in d['metadata']['name']
    if d['kind']=='PrometheusRule':assert all('record'in r and 'alert'not in r for g in d['spec']['groups']for r in g['rules'])
    if d['kind']=='ConfigMap'and d['metadata']['name']=='kaas-dev-r3-jmx-metrics':assert hashlib.sha256(d['data']['metrics.yml'].encode()).hexdigest()=='aaa220b84f530474d3664b2181b39d60277c7b67da35c051c97b0d76874e8cc7'
result={'status':'OFFLINE_REFERENCE_RENDER_AND_CATALOG_PASS','resources':26,'source_commit':catalog['source_commit'],'kind_counts':dict(collections.Counter(d['kind']for d in docs)),'jobs_builds_raw_secrets_or_registrations':0,'deployed':False,'cluster_requests':0,'limitation':'Local rendering/semantic/source catalog checks only; prerequisite/target adaptation and deployment not performed.'}
(ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
