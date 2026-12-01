#!/usr/bin/env python3
"""Client process guard. Image ships disabled; independent arming file required."""
import json,math,os,sys,time

def deny():
    print('R304_EXECUTION_DISABLED_OR_DEADLINE',file=sys.stderr)
    raise SystemExit(78)

def main():
    try:
        if open('/arming/enabled',encoding='utf-8').read().strip()!='true':deny()
        with open('/runtime/runtime.json',encoding='utf-8')as f:r=json.load(f)
        if r.get('execution_authorized')is not True or r.get('deployment_authorized')is not True or r.get('mode')!='ONE_BOUNDED_PAYLOAD_RUN':deny()
        start=r.get('job_start_unix_ms');now=time.time()*1000
        if type(start)is not int or start<0 or not 0<=now-start<=45000:deny()
        seconds=min(285,math.floor((start+295000-now)/1000))
        if seconds<1:deny()
        if os.environ.get('K6_OUT')or os.environ.get('K6_HTTP_DEBUG'):deny()
    except (OSError,ValueError,TypeError):deny()
    env=dict(os.environ,R3_RUNTIME_FILE='/runtime/runtime.json',R3_SOURCE_ROOT='/opt/r3',K6_NO_USAGE_REPORT='true')
    args=['/usr/bin/timeout','--signal=TERM','--kill-after=5s',str(seconds)+'s','/opt/r3/k6','run','--address=127.0.0.1:0','/opt/r3/entrypoint.js']
    os.execve(args[0],args,env)

if __name__=='__main__':main()
