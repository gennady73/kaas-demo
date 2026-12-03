"""In-container fail-closed, finite launcher. Contains no fault capability."""
import hashlib,json,os,subprocess,time,sys
from pathlib import Path

def main():
    if sys.flags.optimize:raise RuntimeError("optimized Python disabled")
    root=Path('/recovery');r=json.loads((root/'runtime.json').read_text());p=json.loads((root/'plan.json').read_text())
    assert r['execution_enabled'] is True and r['phase'] in ['inspect','seed','recover']
    assert r['deletion_enabled'] is False and r['external_notifications_enabled'] is False
    assert type(r['worker_start_ms']) is int and 0<=time.time()*1000-r['worker_start_ms']<=45000
    assert hashlib.sha256((root/'plan.json').read_bytes()).hexdigest()==r['plan_sha256']
    manifest=json.loads((root/'sources.json').read_text())
    assert set(manifest)=={'core.mjs','worker.js','launcher.py','Topology.java','log4j2.properties','inspect.js'}
    assert hashlib.sha256((root/'sources.json').read_bytes()).hexdigest()==r['sources_sha256']
    for name,digest in manifest.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
    assert not os.environ.get('R307_ROOT')
    assert not os.environ.get('K6_OUT') and not os.environ.get('K6_HTTP_DEBUG')
    binary=Path('/opt/r3/k6');assert hashlib.sha256(binary.read_bytes()).hexdigest()==r['binary_sha256']
    command=['java','-Xms32m','-Xmx128m','-XX:MaxMetaspaceSize=128m','-XX:ReservedCodeCacheSize=32m','-XX:ActiveProcessorCount=1','-Dlog4j2.configurationFile=/recovery/log4j2.properties','--source','17','--class-path','/opt/kafka/libs/*','/recovery/Topology.java']
    observed=subprocess.run(command,timeout=20,capture_output=True,text=True);assert observed.returncode==0
    rows=[json.loads(line.split('R305_TOPOLOGY ',1)[1])for line in observed.stdout.splitlines()if line.startswith('R305_TOPOLOGY ')];assert len(rows)==4
    for topic in ['kaas-sbx-a-events','kaas-sbx-b-events']:
        row=next(x for x in rows if x['topic']==topic);assert row['leader']==0 and set(row['replicas'])==set(row['ISR'])=={0,1}
    for row in rows:print('R307_TOPOLOGY '+json.dumps(row),flush=True)
    seconds=int((r['worker_start_ms']+115000-time.time()*1000)//1000);assert seconds>0
    command=['/usr/bin/timeout','--signal=TERM','--kill-after=3s',str(seconds)+'s',str(binary),'run','--address=127.0.0.1:0','/recovery/'+('inspect.js' if r['phase']=='inspect' else 'worker.js')]
    os.execve(command[0],command,dict(os.environ,K6_NO_USAGE_REPORT='true'))
if __name__=='__main__':
    try:main()
    except Exception:raise SystemExit('R307_DISABLED_OR_PRECONDITION_FAILED')
