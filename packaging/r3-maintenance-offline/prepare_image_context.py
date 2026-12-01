#!/usr/bin/env python3
"""Assemble/verify a local image context only. Never builds,pushes or runs an image."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile

ROOT=Path(__file__).resolve().parents[2]
BASE='registry.redhat.io/amq-streams/kafka-42-rhel9@sha256:ce7dc91b664600c6f06e1df3d6b56a4684bb779865d9c28b4df648addd89189d'
FILES=['entrypoint.js','inspect.js','driver.mjs','core.mjs','payload/adapter.mjs','payload/sample.disabled.json']
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--binary',required=True,type=Path);ap.add_argument('--binary-sha256',required=True);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args()
 binary=a.binary.read_bytes()
 if hashlib.sha256(binary).hexdigest()!=a.binary_sha256:ap.error('binary_digest_mismatch')
 if a.output.exists():ap.error('output_must_not_exist')
 blobs={n:(ROOT/'tests/r3-data'/n).read_bytes()for n in FILES};blobs['k6']=binary
 # Inspect imports only; the disabled default function is never invoked in build.
 docker=f'''FROM {BASE}
USER 0
WORKDIR /opt/r3
COPY . /opt/r3/
RUN sha256sum -c SHA256SUMS && test -x /usr/bin/timeout && ./k6 inspect ./entrypoint.js >/dev/null
USER 1001
ENTRYPOINT ["/usr/bin/timeout","--signal=TERM","--kill-after=5s","295s","/opt/r3/k6","run","/opt/r3/entrypoint.js"]
'''
 blobs['Dockerfile']=docker.encode();manifest=''.join(hashlib.sha256(v).hexdigest()+'  '+n+'\n'for n,v in sorted(blobs.items()));blobs['SHA256SUMS']=manifest.encode()
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with tarfile.open(a.output,'w')as tar:
  for n,v in sorted(blobs.items()):
   item=tarfile.TarInfo(n);item.size=len(v);item.mode=0o755 if n=='k6'else 0o444;item.mtime=0;item.uid=0;item.gid=0;tar.addfile(item,io.BytesIO(v))
 with tarfile.open(a.output)as tar:
  assert set(tar.getnames())==set(blobs)
  for n,v in blobs.items():assert tar.extractfile(n).read()==v
 print(json.dumps({'status':'OFFLINE_CONTEXT_ASSEMBLED_AND_REOPEN_VERIFIED','archive_sha256':hashlib.sha256(a.output.read_bytes()).hexdigest(),'files':len(blobs),'base_image':BASE,'binary_sha256':a.binary_sha256,'actual_image_build':False,'deployment_enabled':False,'workloads_enabled':False,'entrypoint':'Always stops with r3_candidate_deployment_and_workloads_disabled; no runtime activation shipped'},indent=2))
if __name__=='__main__':main()
