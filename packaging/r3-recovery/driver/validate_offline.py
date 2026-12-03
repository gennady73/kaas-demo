#!/usr/bin/env python3
"""Offline implementation checks; optional real-binary inspect, never k6 run/oc API."""
import argparse,hashlib,json,os,shutil,subprocess,sys,tempfile,re
from pathlib import Path
from adapter import render,BINARY
from audit import read
from main import verify_lock
HERE=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--binary',type=Path);args=parser.parse_args();verify_lock();E=HERE/'validation';E.mkdir(exist_ok=True)
    commands=[('worker-tests',['node',str(HERE/'test-core.mjs')]),('controller-tests',[sys.executable,'-m','unittest','discover','-s',str(HERE),'-p','test_driver.py','-v'])]
    for name,command in commands:
        p=subprocess.run(command,capture_output=True,text=True,timeout=45);(E/(name+'.stdout')).write_text(p.stdout);(E/(name+'.stderr')).write_text(p.stderr)
        if p.returncode:raise RuntimeError(name+' failed')
    profile=read(HERE/'profile.disabled.json');rendered=HERE/'rendered';rendered.mkdir(exist_ok=True)
    import yaml
    for phase in ['inspect','seed','recover']:
        resources=render(profile['plan'],phase,phase);assert resources[-1]['spec']['suspend']is True and json.loads(resources[0]['data']['runtime.json'])['execution_enabled']is False
        (rendered/(phase+'.yaml.disabled')).write_text(yaml.safe_dump_all(resources,sort_keys=False))
    native='NOT_REPEATED_USE_EXISTING_RECEIPT'
    if args.binary:
        assert hashlib.sha256(args.binary.read_bytes()).hexdigest()==BINARY
        p=dict(profile['plan']);p['baselines']={'a':10,'b':29}
        with tempfile.TemporaryDirectory(prefix='r307-offline-inspect-')as temp:
            root=Path(temp);cm,_=render(p,'seed','native-inspect')
            for name,raw in cm['data'].items():(root/name).write_text(raw)
            runtime=json.loads((root/'runtime.json').read_text());runtime['execution_enabled']=True;(root/'runtime.json').write_text(json.dumps(runtime));(root/'k6-config.json').write_text('{}')
            env={k:v for k,v in os.environ.items()if k not in ['K6_OUT','K6_HTTP_DEBUG']};env['K6_NO_USAGE_REPORT']='true'
            command=[str(args.binary.resolve()),'--config',str(root/'k6-config.json'),'inspect','-e','R307_ROOT='+str(root),'--execution-requirements',str(root/'worker.js')]
            p=subprocess.run(command,capture_output=True,text=True,env=env,timeout=20);(E/'k6-inspect.stdout').write_text(p.stdout);(E/'k6-inspect.stderr').write_text(p.stderr);assert p.returncode==0,p.stderr
            assert set(json.loads(p.stdout)['scenarios'])=={'a','b'};native='PASS_REAL_BINARY_INIT_ONLY_NO_CLIENTS'
    result={'status':'OFFLINE_IMPLEMENTATION_PASS_NOT_LIVE_RECOVERY','worker_checks':int(re.search(r'TOTAL (\d+) OFFLINE',(E/'worker-tests.stdout').read_text()).group(1)),'python_regressions':int(re.search(r'Ran (\d+) tests',(E/'controller-tests.stderr').read_text()).group(1)),'native_inspection':native,'binary_sha256':BINARY,'implementation_lock_sha256':hashlib.sha256((HERE/'implementation-lock.json').read_bytes()).hexdigest(),'current_source_sha256':json.loads((HERE/'implementation-lock.json').read_text()),'disabled_rendered_phases':['inspect','seed','recover'],'real_cluster_requests':0,'real_Kafka_clients_started':0,'real_faults':0,'live_recovery_qualified':False,'R3_08_status':'SUSPENDED_BY_OWNER_REAL_ENVIRONMENT_LATER'}
    (E/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='current_source_sha256'},indent=2))
if __name__=='__main__':main()
