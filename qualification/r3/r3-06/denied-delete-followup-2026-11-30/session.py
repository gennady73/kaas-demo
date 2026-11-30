"""Manual session driver; no operation runs unless explicitly invoked with a stage path.
Requires the coordinating workspace API CA; see README.
"""
from pathlib import Path
source=Path(__file__).resolve().parent.parent/'registry-bounded-2026-11-30/validate.py'
__file__=str(source)
exec(compile(source.read_text().split('try:\n identity=')[0],str(source),'exec'))
OUT=ROOT/'kaas-demo/qualification/r3/r3-06/denied-delete-followup-2026-11-30'
record={'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':[],'scope':'Resolve synthetic c5-denied profile, verify no-role Registry permissions, investigate deletion405','cluster_writes':0,'kafka_requests':0}
import sys
try:
 assert kg('/apis/user.openshift.io/v1/users/~')['metadata']['name']=='admin'
 record['jobs_before']=jobs();save();print('SESSION_READY; four Jobs suspended active0',flush=True)
 for line in sys.stdin:
  line=line.strip()
  if line=='EXIT':break
  if line:
   try:exec(compile(Path(line).read_text(),line,'exec'),globals());save();print('STAGE_COMPLETE',flush=True)
   except Exception as e:
    import traceback
    traceback.print_tb(e.__traceback__);record['last_error_type']=type(e).__name__;save();print('STAGE_FAILED',type(e).__name__,flush=True)
finally:
 try:record['jobs_after']=jobs();record['jobs_unchanged']=record['jobs_before']==record['jobs_after']
 except Exception as e:record['jobcheck_error']=type(e).__name__
 record['http_requests']=count;record['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();tokens.clear();token=''
