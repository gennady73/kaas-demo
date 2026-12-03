from pathlib import Path
import json,yaml,subprocess,hashlib,collections,argparse,re
R=Path(__file__).resolve().parents[1];B=R/'blueprint';parser=argparse.ArgumentParser(description='Offline export of a pinned service reference; never applies resources');parser.add_argument('--source-commit',default='61fb7edabb648bee4996b13ccd23b1a8a3359542');version=parser.parse_args().source_commit
assert re.fullmatch('[0-9a-f]{40}',version),'full source commit required'
files=['platform/kafka/nodepool.yaml','platform/kafka/kafka.yaml','environments/sandbox-tenants/a/resources.yaml','environments/sandbox-tenants/b/resources.yaml','packaging/r3-quota-metrics/candidate/metrics-configmap.yaml.disabled','qualification/r3/r3-03/activation-execution/candidate/broker-scrape/podmonitor.yaml.disabled','governance/c5-registry/rendered/postgres/resources.yaml','deployment/first-healthy-2026-11-27/registry/resources.yaml','packaging/r3-maintenance-offline/monitoring/broker.yaml.disabled']
resources=[];index=[];identities=set()
for name in files:
 raw=subprocess.check_output(['git','show',version+':'+name],cwd=R)
 for obj in yaml.safe_load_all(raw):
  if not obj:continue
  assert obj['kind']not in ['Job','CronJob','Secret','Application','Build','BuildConfig','KeycloakRealmImport']
  ident=(obj['apiVersion'],obj['kind'],obj['metadata'].get('namespace'),obj['metadata']['name']);assert ident not in identities;identities.add(ident)
  if obj['kind']=='PrometheusRule':assert all('record'in rule and 'alert'not in rule for group in obj['spec']['groups']for rule in group['rules'])
  resources.append(obj);index.append({'kind':obj['kind'],'namespace':obj['metadata'].get('namespace'),'name':obj['metadata']['name'],'source_path':name,'source_commit':version,'source_file_sha256':hashlib.sha256(raw).hexdigest(),'semantic_sha256':hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()})
(B/'sandbox-service/resources.yaml').write_text('# OFFLINE REFERENCE EXPORT. Not registered, applied or a production profile.\n'+yaml.safe_dump_all(resources,sort_keys=False))
(B/'sandbox-service/kustomization.yaml').write_text('apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nresources:\n- resources.yaml\n')
(B/'resource-catalog.json').write_text(json.dumps({'status':'OFFLINE_REFERENCE_BLUEPRINT_NOT_DEPLOYED','source_commit':version,'deployment_enabled':False,'automatic_sync_enabled':False,'resources':index,'excluded':'Test Jobs, probes, evidence services, builds, smoke fixtures, bootstrap realm import and Argo registration. Existing IdP/operator/namespace/Secret/CA/bootstrap contracts are prerequisites.','kind_counts':dict(collections.Counter(x['kind']for x in resources))},indent=2)+'\n')
print('OFFLINE_SERVICE_BLUEPRINT',len(resources),'resources',collections.Counter(x['kind']for x in resources))
