#!/usr/bin/env python3
"""Default: validate/render disabled inputs locally. --run requires explicit approval."""
import argparse,hashlib,json,time
from pathlib import Path
from audit import read
from adapter import OCAdapter,render
from coordinator import Coordinator,require
import yaml

def verify_lock(approval=None):
    lock=Path(__file__).with_name('implementation-lock.json');raw=lock.read_bytes();repo=Path(__file__).resolve().parents[3]
    if approval is not None:require(approval.get('implementation_sha256')==hashlib.sha256(raw).hexdigest(),'implementation approval mismatch')
    for name,digest in json.loads(raw).items():require(hashlib.sha256((repo/name).read_bytes()).hexdigest()==digest,'implementation drift: '+name)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--profile',type=Path,default=Path(__file__).with_name('profile.disabled.json'));parser.add_argument('--out',type=Path,required=True);parser.add_argument('--run',action='store_true');parser.add_argument('--approval',type=Path);args=parser.parse_args()
    raw=args.profile.read_bytes();profile=read(args.profile)
    require(profile['execution_enabled'] is False and profile['deletion_enabled'] is False and profile['external_notifications_enabled'] is False,'profile must stay disabled')
    if args.run:
        require(args.approval is not None,'approval file required');approval=read(args.approval);require(approval['profile_sha256']==hashlib.sha256(raw).hexdigest(),'approval/profile mismatch')
        require(approval.get('live_execution')is True and approval.get('one_controlled_fault')is True and approval.get('target_pod_uid')and approval.get('authority_reference'),'exact operation authority required')
        require(type(approval.get('not_before_unix'))in [int,float]and type(approval.get('not_after_unix'))in [int,float]and 0<approval['not_after_unix']-approval['not_before_unix']<=1200 and approval['not_before_unix']<=time.time()<approval['not_after_unix'],'approved window required')
        verify_lock(approval);args.out.mkdir(exist_ok=False,parents=True);port=OCAdapter(args.out,profile,enabled=True);port.deadline=approval['not_after_unix'];port.expected_lock=approval['implementation_sha256']
        result=Coordinator(port,args.out).run(profile,approval);print(json.dumps(result));return 0 if result['status']=='PASS_RST01_CONTROLLED_FOLLOWER_ONLY'else 2
    verify_lock();args.out.mkdir(exist_ok=False,parents=True)
    for phase in ['inspect','seed','recover']:
        (args.out/(phase+'.yaml.disabled')).write_text(yaml.safe_dump_all(render(profile['plan'],phase,phase),sort_keys=False))
    print('DISABLED_RENDER_ONLY_NO_CLUSTER_ACCESS');return 0
if __name__=='__main__':
    try:raise SystemExit(main())
    except (AssertionError,ValueError,KeyError):raise SystemExit('R307_INPUT_OR_AUTHORITY_REJECTED')
