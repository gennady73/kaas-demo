j,ps,terminal=read_job(FRESH_JOB,F)
if terminal:
 import re
 log=(F/'client.log').read_text();lines=[x for x in log.splitlines()if 'completion_receipt'in x and 'source=console'in x];assert len(lines)==1
 match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',lines[0]);assert match
 result=json.loads(json.loads(match.group(1)));(F/'runtime-result.json').write_text(json.dumps(result,indent=2)+'\n');print('FRESH_RUNTIME_RESULT',result,flush=True)
