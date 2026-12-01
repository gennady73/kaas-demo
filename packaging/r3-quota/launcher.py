#!/usr/bin/env python3
"""Anchored <=295s quota diagnostic; verify shared leader before Kafka data."""
import json,math,os,sys,time,subprocess,hashlib
try:
 assert open('/arming/enabled').read().strip()=='true'
 with open('/quota/runtime.json')as f:r=json.load(f)
 with open('/quota/plan.json')as f:plan=json.load(f)
 source_raw=open('/quota/sources.json','rb').read();assert hashlib.sha256(source_raw).hexdigest()==r['sources_sha256']
 manifest=json.loads(source_raw);assert set(manifest['files'])=={'Topology.java','core.mjs','launcher.py','log4j2.properties','quota.js'}
 for name,digest in manifest['files'].items():assert hashlib.sha256(open('/quota/'+name,'rb').read()).hexdigest()==digest
 assert hashlib.sha256(open('/quota/plan.json','rb').read()).hexdigest()==r['plan_sha256']
 assert r['schema']=='r305-runtime/v1'and r['execution_authorized']is True and r['deployment_authorized']is True and r['deletion_enabled']is False and r['external_notifications_enabled']is False
 start=r['job_start_unix_ms'];now=time.time()*1000;assert type(start)is int and 0<=now-start<=45000
 assert not os.environ.get('K6_OUT')and not os.environ.get('K6_HTTP_DEBUG')
 # Metadata-only precondition. Same image/JVM and client mounts already verified.
 args=['java','-Xms32m','-Xmx128m','-XX:MaxMetaspaceSize=128m','-XX:ReservedCodeCacheSize=32m','-XX:ActiveProcessorCount=1','-Dlog4j2.configurationFile=/quota/log4j2.properties','--source','17','--class-path','/opt/kafka/libs/*','/quota/Topology.java']
 result=subprocess.run(args,capture_output=True,text=True,timeout=20);assert result.returncode==0
 rows=[json.loads(line.split('R305_TOPOLOGY ',1)[1])for line in result.stdout.splitlines()if line.startswith('R305_TOPOLOGY ')];assert len(rows)==4
 for topic in [plan['topic_A'],plan['topic_B']]:
  row=next(x for x in rows if x['topic']==topic);assert row['leader']==plan['broker']and row['partition']==0 and len(row['ISR'])==len(row['replicas'])==2
 for row in rows:print('R305_TOPOLOGY '+json.dumps(row),flush=True)
 now=time.time()*1000;seconds=min(280,math.floor((start+290000-now)/1000));assert seconds>=1
except (OSError,ValueError,KeyError,TypeError,AssertionError,StopIteration,subprocess.TimeoutExpired):
 print('R305_DISABLED_DEADLINE_OR_TOPOLOGY_PRECONDITION',file=sys.stderr);sys.exit(78)
args=['/usr/bin/timeout','--signal=TERM','--kill-after=5s',str(seconds)+'s','/opt/r3/k6','run','--address=127.0.0.1:0','/quota/quota.js']
os.execve(args[0],args,dict(os.environ,K6_NO_USAGE_REPORT='true'))
