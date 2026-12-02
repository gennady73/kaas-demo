#!/usr/bin/env python3
"""Run local JMX exporter fixtures with a pre-fetched, hash-pinned jar. No network code."""
import argparse,hashlib,json,os,shutil,subprocess,tempfile,time
from pathlib import Path
import yaml

def canonical(rows):
 return sorted(rows,key=lambda r:(r['name'],json.dumps(r['labels'],sort_keys=True),str(r['value'])))
def relevant(rows):return [r for r in rows if not r['name'].startswith('jmx_')]
def check_rows(actual,expected):
 return canonical(actual)==canonical(expected)
def self_value(rows,name):
 match=[r['value'] for r in rows if r['name'] in [name,name.removesuffix('_total')] and not r['labels']]
 return match[0] if len(match)==1 else None

def safe_collector_config(raw):
 config=yaml.safe_load(raw)
 if not isinstance(config,dict) or set(config)!={'lowercaseOutputName','rules'}:
  raise ValueError('Offline validation accepts only lowercaseOutputName and rules; no remote transport or customizer settings')
 if config['lowercaseOutputName'] is not True or not isinstance(config['rules'],list):
  raise ValueError('Unexpected collector configuration')
 return config

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--exporter-jar',type=Path,required=True);parser.add_argument('--java-home',type=Path)
 parser.add_argument('--candidate',type=Path);parser.add_argument('--out',type=Path,required=True)
 args=parser.parse_args();here=Path(__file__).resolve().parent;package=here.parent
 candidate=args.candidate or package/'candidate/metrics.yml.proposed';baseline=package/'rollback/metrics.yml.original';lock=json.loads((here/'artifact-lock.json').read_text())
 safe_collector_config(candidate.read_text());safe_collector_config(baseline.read_text())
 raw=args.exporter_jar.read_bytes();assert hashlib.sha256(raw).hexdigest()==lock['sha256'],'Wrong exporter artifact'
 assert hashlib.sha512(raw).hexdigest()==lock['sha512'],'Wrong exporter SHA-512'
 java=str(args.java_home/'bin/java') if args.java_home else shutil.which('java');javac=str(args.java_home/'bin/javac') if args.java_home else shutil.which('javac');assert java and javac
 assert not args.out.exists(),'Use a new output directory';args.out.mkdir(parents=True)
 env=dict(os.environ)
 for n in ['JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS','KUBECONFIG']:env.pop(n,None)
 started=time.monotonic()
 version=subprocess.run([java,'-version'],capture_output=True,text=True,check=True,env=env,timeout=10)
 (args.out/'java-version.txt').write_text(version.stderr+version.stdout)
 with tempfile.TemporaryDirectory(prefix='kaas-exporter-fixtures-') as build:
  compile_cmd=[javac,'-d',build,str(here/'ExporterFixtureRunner.java')]
  c=subprocess.run(compile_cmd,capture_output=True,text=True,env=env,timeout=30)
  (args.out/'compile.stdout').write_text(c.stdout);(args.out/'compile.stderr').write_text(c.stderr)
  c.check_returncode()
  cmd=[java,'-cp',build,'ExporterFixtureRunner',str(args.exporter_jar.resolve()),str(here/'fixtures.yaml'),str(candidate.resolve()),str(baseline),str((args.out/'actual.json').resolve())]
  p=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=60)
  (args.out/'runner.stdout').write_text(p.stdout);(args.out/'runner.stderr').write_text(p.stderr);p.check_returncode()
 actual=json.loads((args.out/'actual.json').read_text());fixtures=yaml.safe_load((here/'fixtures.yaml').read_text());expected={c['id']:c['expected'] for c in fixtures['cases']};checks=[]
 if len(expected)!=len(fixtures['cases']) or sorted(x['id'] for x in actual['cases'])!=sorted(expected):raise ValueError('Missing/duplicate fixture execution')
 for row in actual['cases']:
  good=check_rows(row['samples'],expected[row['id']]);no_errors=row['scrape_errors'] and all(x['value']==0.0 for x in row['scrape_errors'])
  checks.append({'id':row['id'],'passed':bool(good and no_errors),'sample_count':len(row['samples']),'expected_sample_count':len(expected[row['id']]),**({} if good else {'actual':row['samples'],'expected':expected[row['id']]})})
 reload=actual['reload']
 for name,expect in [('baseline',fixtures['reload_expected_baseline']),('candidate',fixtures['reload_expected_candidate']),('invalid_reload',fixtures['reload_expected_candidate']),('rollback',fixtures['reload_expected_baseline'])]:
  checks.append({'id':'file-reload-'+name,'passed':check_rows(relevant(reload[name]),expect),'sample_count':len(relevant(reload[name])),'expected_sample_count':len(expect)})
 checks.append({'id':'invalid-reload-reported-and-last-good-retained','passed':reload['invalid_reload_counters']['configReloadFailure']==1.0 and self_value(reload['invalid_reload'],'jmx_scrape_error')==0.0})
 checks.append({'id':'forward-and-rollback-reload-successes','passed':reload['candidate_counters']['configReloadSuccess']==1.0 and reload['rollback_counters']['configReloadSuccess']==2.0})
 checks.append({'id':'offline-containment','passed':actual['network_servers_started']==actual['remote_jmx_connections']==actual['kafka_clients']==0})
 failures=[x for x in checks if not x['passed']]
 report={'status':'PASS' if not failures else 'FAIL','scope':'Local DynamicMBean and temporary-file collector tests; no live broker/client tests','artifact':lock,'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'baseline_sha256':hashlib.sha256(baseline.read_bytes()).hexdigest(),'fixtures_sha256':hashlib.sha256((here/'fixtures.yaml').read_bytes()).hexdigest(),'harness_sha256':hashlib.sha256((here/'ExporterFixtureRunner.java').read_bytes()).hexdigest(),'checks':checks,'check_count':len(checks),'failed_count':len(failures),'elapsed_seconds':round(time.monotonic()-started,3),'cluster_access':False,'deployment':False,'job_mutation':False,'live_tests':False,'vendor_binary_validated':False,'limitation':'Upstream1.5.0 release verified against Strimzi0.51.0 SHA-512; installed1.5.0.redhat-00001 not executed.'}
 (args.out/'result.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
 print(json.dumps({'status':report['status'],'checks':len(checks),'failed':len(failures),'failed_ids':[x['id'] for x in failures],'elapsed_seconds':report['elapsed_seconds']}))
 return 1 if failures else 0
if __name__=='__main__':raise SystemExit(main())
