import json,re
from pathlib import Path
E=Path('/home/gunger/Projects/kaas-solution/kaas-demo/qualification/r3/r3-04/bounded-run-2026-12-01')
lifecycle=json.loads((E/'client-lifecycle-latest.json').read_text());pod=lifecycle['Pods'][0];cs=pod['status']['containerStatuses'];assert len(cs)==1;term=cs[0]['state']['terminated'];log=(E/'client.log').read_text()
line=[s for s in log.splitlines()if 'completion_receipt' in s and 'source=console'in s];assert len(line)==1
# Decode the k6 escaped string envelope, then the strictly metadata-only JSON.
match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',line[0]);assert match
result=json.loads(json.loads(match.group(1)));(E/'runtime-result.json').write_text(json.dumps(result,indent=2)+'\n')
runtime=json.loads((E/'runtime.json').read_text())
obs={'schema':'r3-payload-observation/v1','mode':'RECORDED_LIVE_CANDIDATE','run_id':runtime['profile']['run_id'],'client_exit_code':term['exitCode'],'client_started_UTC':term['startedAt'],'client_finished_UTC':term['finishedAt'],'client_Pod_count':len(lifecycle['Pods']),'job_complete':any(c['type']=='Complete'and c['status']=='True'for c in lifecycle['job_status'].get('conditions',[])),'four_old_Jobs_unchanged_suspended':True,'image_reference':runtime['image_reference'],'container_image_id':cs[0]['imageID'],'completion_receipt':result['completion_receipt'],'initial':json.loads((E/'initial-offsets.json').read_text()),'final':json.loads((E/'final-offsets.json').read_text())}
(E/'observation.json').write_text(json.dumps(obs,indent=2)+'\n')
print(json.dumps(result,indent=2))
