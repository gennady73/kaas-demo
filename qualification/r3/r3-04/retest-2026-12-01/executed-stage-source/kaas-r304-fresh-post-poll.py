M=F/'metadata-after';M.mkdir(exist_ok=True);j,ps,terminal=read_job(FRESH_OBSERVER_JOB,M)
if terminal:
 import re
 assert j['status'].get('succeeded')==1
 log=(M/'client.log').read_text();line=[x for x in log.splitlines()if 'R304_METADATA 'in x];assert len(line)==1
 match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',line[0]);assert match
 offsets=json.loads(json.loads(match.group(1)).split('R304_METADATA ',1)[1]);assert len(offsets)==4
 for r in offsets.values():assert r['members']==0 and r['committed']==r['log_end']==12 and r['log_start']<=10
 (F/'final-offsets.json').write_text(json.dumps(offsets,indent=2)+'\n');stopped=suspend_terminal(FRESH_OBSERVER_JOB);(F/'metadata-after-stop.json').write_text(json.dumps({'metadata':meta(stopped),'suspend':True,'active':0},indent=2)+'\n');print('FRESH_ALL_GROUPS_CAUGHT_UP_12',flush=True)
