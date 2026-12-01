#!/usr/bin/env python3
"""Static package/pin validation only: no client, cluster or network calls."""
import hashlib,json,re,yaml
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def validate():
 source=json.loads((P/'source-manifest.json').read_text());inputs=json.loads((P/'build-inputs.json').read_text());runtime=json.loads((P/'runtime.disabled.json').read_text());image=json.loads((P/'image.json').read_text())
 assert source['binary_sha256']==runtime['expected_binary_sha256']==image['binary_sha256']==inputs['binary_sha256']
 assert sha((P/'source-manifest.json').read_bytes())==runtime['expected_source_manifest_sha256']==image['source_manifest_sha256']
 for name,digest in source['files'].items():assert sha((R/'tests/r3-data'/name).read_bytes())==digest
 for name,digest in inputs['native_source_files_sha256'].items():assert sha((R/name).read_bytes())==digest
 assert source['native_mapping']=='KAAS_R3_DATA_CONFLUENT_2_14_V2'
 assert runtime['execution_authorized']is False and runtime['deployment_authorized']is False and runtime['job_start_unix_ms']is None and runtime['authority_reference']is None and runtime['expected_plan_sha256']is None
 assert runtime['mode']=='PREPARED_DISABLED'and runtime['deletion_enabled']is False and runtime['external_notifications_enabled']is False
 assert runtime['image_reference']==image['image']and re.fullmatch(r'.+@sha256:[a-f0-9]{64}',image['image'])
 docs=list(yaml.safe_load_all((P/'client.disabled.yaml').read_text()));assert len(docs)==3
 arm,config,job=docs;assert arm['data']['enabled']=='false'and arm['immutable']is True and config['immutable']is True
 assert json.loads(config['data']['runtime.json'])==runtime
 spec=job['spec'];assert spec['suspend']is True and spec['backoffLimit']==0 and spec['activeDeadlineSeconds']==295 and spec['parallelism']==spec['completions']==1 and 'ttlSecondsAfterFinished'not in spec
 pod=spec['template']['spec'];assert pod['serviceAccountName']=='kaas-r2-harness'and pod['automountServiceAccountToken']is False and pod['restartPolicy']=='Never'and pod['terminationGracePeriodSeconds']==0
 assert pod['securityContext']['runAsUser']==pod['securityContext']['fsGroup']==1000770000
 c=pod['containers'][0];assert len(pod['containers'])==1 and c['image']==image['image']and c['securityContext']['readOnlyRootFilesystem']is True and c['securityContext']['allowPrivilegeEscalation']is False
 assert spec['template']['metadata']['labels']['kaas.example.com/r2-component']=='client'
 assert pod['affinity']['podAffinity']['requiredDuringSchedulingIgnoredDuringExecution'][0]['labelSelector']['matchLabels']=={'kaas.example.com/r2-component':'evidence'}
 volumes={v['name']:v for v in pod['volumes']};assert volumes['evidence']['persistentVolumeClaim']['claimName']=='kaas-r2-native-evidence'
 assert volumes['cluster-ca']['configMap']['name']=='kaas-r2-cluster-ca'
 for i,name in enumerate(['kaas-sbx-a-producer','kaas-sbx-a-consumer','kaas-sbx-b-producer','kaas-sbx-b-consumer']):assert volumes['credential-'+str(i)]['secret']['secretName']==name
 return {'status':'STATIC_DISABLED_PACKAGE_VALID','source_files':len(source['files']),'native_files':len(inputs['native_source_files_sha256']),'client_deployment_enabled':False,'client_workloads_enabled':False,'live_payload_qualified':False}
if __name__=='__main__':print(json.dumps(validate(),indent=2))
