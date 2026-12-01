j,ps,terminal=read_job(DRAIN_JOB,D)
if terminal:
 import re
 log=(D/'client.log').read_text();line=[x for x in log.splitlines()if 'R304_DRAIN 'in x and 'source=console'in x];assert len(line)==1
 match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',line[0]);assert match
 payload=json.loads(json.loads(match.group(1)).split('R304_DRAIN ',1)[1]);(D/'runtime-result.json').write_text(json.dumps(payload,indent=2)+'\n');print('DRAIN_RESULT',payload,flush=True)
