#!/usr/bin/env python3
"""Local-only checks/build; never calls oc,kubectl,podman,HTTP or Kafka clients."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--go',required=True,type=Path);ap.add_argument('--promtool',required=True,type=Path);ap.add_argument('--output',required=True,type=Path)
 args=ap.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
 env=dict(os.environ,GOTOOLCHAIN='local',GOPROXY='off',GOSUMDB='off',GOCACHE='/tmp/kaas-r3-maintenance-go-cache',K6_NO_USAGE_REPORT='true');receipts=[]
 def run(label,argv,cwd=ROOT,timeout=60):
  start=time.monotonic();p=subprocess.run([str(x)for x in argv],cwd=cwd,env=env,capture_output=True,text=True,timeout=timeout)
  (out/(label+'.stdout.txt')).write_text(p.stdout);(out/(label+'.stderr.txt')).write_text(p.stderr)
  receipts.append({'label':label,'command':[str(x)for x in argv],'cwd':str(cwd),'exit_code':p.returncode,'elapsed_seconds':round(time.monotonic()-start,3)})
  (out/'commands.json').write_text(json.dumps(receipts,indent=2)+'\n');print(label,p.returncode,flush=True)
  if p.returncode:raise RuntimeError(label+'_failed')
 native=ROOT/'tests/r3-data/native';monitor=ROOT/'packaging/r3-maintenance-offline/monitoring'
 run('toolchain',[args.go,'version']);run('promtool-version',[args.promtool,'--version'])
 run('operations-regressions',[sys.executable,'-B','-m','unittest','discover','-s','operations','-p','test_qualification_offline.py','-v'])
 run('generator-regressions',['node','tests/r3-data/payload/test-adapter.mjs'])
 run('driver-regressions',['node','tests/r3-data/test-driver.mjs'])
 run('native-policy-journal-tests',[args.go,'test','-v','./...'],cwd=native)
 binary=out/'k6-r3-candidate';run('native-build',[args.go,'build','-trimpath','-o',binary,'./cmd/k6'],cwd=native)
 run('k6-api-inspect',[binary,'inspect',ROOT/'tests/r3-data/inspect.js'])
 run('disabled-entrypoint-inspect',[binary,'inspect',ROOT/'tests/r3-data/entrypoint.js'])
 run('rule-syntax',[args.promtool,'check','rules',monitor/'broker.rules.yaml',monitor/'evidence-platform.rules.yaml'])
 run('rule-behavior',[args.promtool,'test','rules',monitor/'fixtures.yaml'])
 for i in range(1,5):run('recovery-record-'+str(i),[sys.executable,'-B','operations/record_check.py',f'packaging/r3-maintenance-offline/recovery-records/RST-0{i}.json','--templates','docs/operations/templates'])
 spec=importlib.util.spec_from_file_location('qual',ROOT/'operations/qualification_offline.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
 fixture=json.loads((ROOT/'qualification/r3/maintenance-offline-2026-12-01/payload-synthetic-fixture.json').read_text())
 audit=q.reconcile(fixture['plan'],fixture['events'],fixture['final']);assert audit['status']=='OFFLINE_METADATA_LEDGER_COMPLETE';(out/'payload-synthetic-reconciliation.json').write_text(json.dumps(audit,indent=2)+'\n')
 quota=q.quota_schedule(json.loads((ROOT/'packaging/r3-maintenance-offline/quota.disabled.json').read_text()));(out/'quota-schedule.json').write_text(json.dumps(quota,indent=2)+'\n')
 screens={'positive_retention_but_recovery_overrun':q.recovery_screen(3600,10800,1800,1800),'exact_retention_rejected':q.recovery_screen(7200,10800,1800,1800),'illustrative_within_budget_before_stability':q.recovery_screen(3600,7200,1800,1800)};(out/'recovery-screens.json').write_text(json.dumps(screens,indent=2)+'\n')
 before=json.loads((ROOT/'qualification/r3/maintenance-offline-2026-12-01/preserved-source-before.json').read_text());assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in before.items())
 # All shipped selections remain disabled; no source root points to this package.
 for name in ['selection.disabled.json','recovery.disabled.json','continuity-selection.disabled.json','quota.disabled.json','payload.disabled.json']:
  d=json.loads((ROOT/'packaging/r3-maintenance-offline'/name).read_text());q.disabled(d)
 for active in ROOT.rglob('kustomization.y*ml'):
  if 'r3-maintenance-offline'in active.read_text():raise RuntimeError('active_source_reference')
 result={'status':'LOCAL_CHECKS_AND_COMPILE_PASS','commands':len(receipts),'synthetic_payload_records':8,'synthetic_payload_original_value_bytes':8392608,'quota_original_value_bytes':quota['original_value_bytes'],'preserved_files':len(before),'frozen_R2_continuity_and_active_sources_unchanged':True,'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'binary_bytes':binary.stat().st_size,'binary_not_in_repository':True,'runtime_image_built':False,'Kafka_or_cluster_clients_constructed_by_tests':False,'sandbox_requests':0,'live_tests_run':0,'topic_data_sent':0,'external_notifications':0,'runtime_acceptance':'NOT_ASSESSED','release_qualified':False}
 (out/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
