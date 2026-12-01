#!/usr/bin/env python3
"""Exact local source/binary context; never starts a build or client."""
import argparse,gzip,hashlib,io,json,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'tests/r3-data'
BASE='registry.redhat.io/amq-streams/kafka-42-rhel9@sha256:ce7dc91b664600c6f06e1df3d6b56a4684bb779865d9c28b4df648addd89189d'
SCRIPTS=['entrypoint.js','session.mjs','runtime-policy.mjs','driver-batch.mjs','core.mjs','payload/adapter.mjs','strict-json.mjs']
def sha(data):return hashlib.sha256(data).hexdigest()
def prepare(binary,out):
 out.mkdir(parents=True,exist_ok=False);raw=binary.read_bytes();binary_hash=sha(raw)
 files={name:(SOURCE/name).read_bytes()for name in SCRIPTS+['inspect.js','launcher.py']}
 manifest={'schema':'r3-payload-sources/v1','files':{name:sha(files[name])for name in SCRIPTS},'binary_sha256':binary_hash,'native_mapping':'KAAS_R3_DATA_CONFLUENT_2_14_V2','SDK':'confluent-kafka-go/librdkafka2.14.0'}
 source_raw=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode();source_hash=sha(source_raw)
 profile=json.loads((ROOT/'packaging/r3-maintenance-offline/payload.disabled.json').read_text());profile['run_id']='r3-payload-PREPARED_NOT_ARMED'
 runtime={'schema':'r3-payload-runtime/v1','mode':'PREPARED_DISABLED','execution_authorized':False,'deployment_authorized':False,'authority_reference':None,'profile':profile,'expected_plan_sha256':None,'expected_source_manifest_sha256':source_hash,'expected_binary_sha256':binary_hash,'image_reference':None,'job_start_unix_ms':None,'maximum_total_seconds':300,'deletion_enabled':False,'external_notifications_enabled':False,'application_retries':0,'required_acks':'all'}
 # Exact runtime values are selected only with later explicit run authority.
 files.update({'k6':raw,'source-manifest.json':source_raw,'runtime.disabled.json':(json.dumps(runtime,indent=2)+'\n').encode()})
 native_files={str(p.relative_to(ROOT)):sha(p.read_bytes())for p in (SOURCE/'native').rglob('*')if p.is_file()and (p.suffix=='.go'or p.name in ['go.mod','go.sum'])}
 provenance={'schema':'r3-payload-build-inputs/v1','base_image':BASE,'binary_sha256':binary_hash,'source_manifest_sha256':source_hash,'native_source_files_sha256':native_files,'source_files_sha256':manifest['files'],'client_deployment_enabled':False,'client_workloads_enabled':False,'live_test_authorized':False}
 files['BUILD-INPUTS.json']=(json.dumps(provenance,indent=2)+'\n').encode()
 files['Dockerfile']=f'''FROM {BASE}
USER 0
WORKDIR /opt/r3
COPY . /opt/r3/
RUN sha256sum -c SHA256SUMS && test -x /usr/bin/timeout && ./k6 inspect ./inspect.js >/dev/null && ./k6 inspect ./entrypoint.js >/dev/null && python3 -c "import json,ssl,hashlib,os,math"
USER 1001
ENTRYPOINT ["python3","/opt/r3/launcher.py"]
'''.encode()
 # OpenShift Docker strategy rewrites Dockerfile to add managed metadata.
 # Hash an identical preserved definition, plus every actual runtime artifact.
 files['submitted-build-definition.txt']=files['Dockerfile']
 files['SHA256SUMS']=''.join(sha(value)+'  '+name+'\n'for name,value in sorted(files.items())if name!='Dockerfile').encode()
 # Local unprivileged inspect uses exactly the staged image sources/config.
 context=out/'context';context.mkdir()
 for name,value in files.items():
  p=context/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(value);p.chmod(0o755 if name=='k6'else 0o644)
 dest=out/'runner-context.tar.gz'
 with dest.open('wb')as f:
  with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='')as gz:
   with tarfile.open(fileobj=gz,mode='w')as tar:
    for name,value in sorted(files.items()):
     info=tarfile.TarInfo(name);info.size=len(value);info.mode=0o755 if name=='k6'else 0o644;info.uid=0;info.gid=0;info.mtime=0;tar.addfile(info,io.BytesIO(value))
 with tarfile.open(dest)as tar:
  assert set(tar.getnames())==set(files)
  for name,value in files.items():assert tar.extractfile(name).read()==value
 receipt={**provenance,'archive_sha256':sha(dest.read_bytes()),'archive_bytes':dest.stat().st_size,'entries':len(files),'exact_archive_reopen_verified':True,'actual_image_build':False}
 (out/'context-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:receipt[k]for k in ['binary_sha256','source_manifest_sha256','archive_sha256','archive_bytes','entries']}))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--binary',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();prepare(a.binary,a.output)
