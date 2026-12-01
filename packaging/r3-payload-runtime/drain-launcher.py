#!/usr/bin/env python3
"""Anchored <=295-second consume-only launcher; independent true arming required."""
import json,math,os,sys,time
try:
 assert open('/arming/enabled').read().strip()=='true'
 with open('/drain/config.json')as f:r=json.load(f)
 assert r['schema']=='r3-payload-drain/v1'and r['execution_authorized']is True and r['deployment_authorized']is True and r['producing_enabled']is False
 start=r['job_start_unix_ms'];now=time.time()*1000;assert type(start)is int and 0<=now-start<=45000
 assert not os.environ.get('K6_OUT')and not os.environ.get('K6_HTTP_DEBUG')
 seconds=min(280,math.floor((start+290000-now)/1000));assert seconds>=1
except (OSError,ValueError,KeyError,TypeError,AssertionError):
 print('R304_DRAIN_DISABLED_OR_DEADLINE',file=sys.stderr);sys.exit(78)
args=['/usr/bin/timeout','--signal=TERM','--kill-after=5s',str(seconds)+'s','/opt/r3/k6','run','--address=127.0.0.1:0','/drain/drain.js']
os.execve(args[0],args,dict(os.environ,K6_NO_USAGE_REPORT='true'))
