MO=D/'metadata-after';MO.mkdir(exist_ok=True);j,ps,terminal=read_job(DRAIN_OBSERVER_JOB,MO)
if terminal:
 import re
 assert j['status'].get('succeeded')==1
 log=(MO/'client.log').read_text();line=[x for x in log.splitlines()if 'R304_METADATA 'in x];assert len(line)==1
 match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',line[0]);assert match
 offsets=json.loads(json.loads(match.group(1)).split('R304_METADATA ',1)[1]);assert len(offsets)==4
 for r in offsets.values():assert r['members']==0 and r['committed']==r['log_end']==10 and r['log_start']<=9
 (D/'final-offsets.json').write_text(json.dumps(offsets,indent=2)+'\n');stopped=suspend_terminal(DRAIN_OBSERVER_JOB);(D/'metadata-after-stop.json').write_text(json.dumps({'metadata':meta(stopped),'suspend':True,'active':0},indent=2)+'\n');print('ALL_FOUR_OLD_GROUPS_CAUGHT_UP_10',flush=True)
