"""Continue the recorded run without creating additional groups or artifacts."""
from pathlib import Path
exec(compile(Path(__file__).with_name('validate.py').read_text().split("try:\n identity=")[0],str(Path(__file__).with_name('validate.py')),'exec'))
previous=json.loads((OUT/'attempt-05.json').read_text())
record['run_id']=previous['run_id'];record['continuation_of']='attempt-05.json';record['uncovered']=['no-role authenticated API permissions: VERIFY_PROFILE','delete lifecycle: server returns 405']
try:
 record['jobs_before']=jobs();sec=kg('/api/v1/namespaces/keycloak/secrets/kaas-c5-realm-bootstrap')['data'];record['authentication']=[]
 for who in ['admin','writer','reader']:
  tokens[who],receipt=authenticate('c5-'+who,base64.b64decode(sec['c5-'+who+'-password']).decode());record['authentication'].append(receipt)
 sec=None
 groups=['/groups/'+record['run_id']+'-'+who for who in ['admin','writer']]
 a,b=[g+'/artifacts/schema' for g in groups]
 before=case('versions_before_rejections','admin','GET',b+'/versions',[200])
 content=case('compatible_v2_exact_readback','reader','GET',b+'/versions/2/content',[200])
 assert json.loads(content)==schema2
 for label,n,schema in [('incompatible_rejected','3',schemaBad),('invalid_avro_rejected','4',{'type':'NOT_AVRO_TYPE'})]:
  response=json.loads(case(label,'writer','POST',b+'/versions',[400] if n=='3' else [422],ver(n,schema)))
  if response.get('name')!=('RuleViolationException' if n=='3' else 'UnprocessableSchemaException'):raise RuntimeError('untyped_rule_rejection')
 after=case('versions_after_rejections','admin','GET',b+'/versions',[200])
 assert json.loads(before)==json.loads(after)
 assert content==case('content_unchanged_after_rejections','reader','GET',b+'/versions/2/content',[200])
 record['rejected_versions_absent']=True;record['content_unchanged']=True
 for state in ['DEPRECATED','ENABLED']:
  case('writer_state_'+state,'writer','PUT',b+'/versions/2/state',[204],{'state':state})
  stateResponse=json.loads(case('reader_state_'+state,'reader','GET',b+'/versions/2/state',[200]))
  if stateResponse.get('state')!=state:raise RuntimeError('state_readback_mismatch')
 for who,path in [('writer',b),('admin',b),('admin',a)]:
  case(who+'_delete_current_policy_'+path.split('-')[-1].split('/')[0],who,'DELETE',path,[405])
  case('artifact_retained_after_disabled_delete','admin','GET',path,[200])
 case('admin_own_metadata_update','admin','PUT',a,[204],{'description':'Completed bounded role/schema validation; retained because deletion returns 405.'})
 case('writer_own_retention_note','writer','PUT',b,[204],{'description':'Completed bounded role/schema validation; retained because deletion returns 405.'})
 record['retained_objects']=[a,b];record['global_rule_types']=json.loads(case('global_rules_final','admin','GET','/admin/rules',[200]))
 record['outcome']='PARTIAL_PASS_NO_ROLE_AND_DELETE_GAPS'
except Exception as e:
 record['outcome']='INCOMPLETE_OR_FAIL';record['stop_reason']=str(e) if isinstance(e,RuntimeError) else type(e).__name__
finally:
 try:record['jobs_after']=jobs();record['jobs_unchanged']=record['jobs_before']==record['jobs_after']
 except Exception as e:record['job_check_error']=type(e).__name__
 record['http_requests']=count;record['elapsed_seconds']=round(time.monotonic()-start,2);record['finished_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();tokens.clear();token='';print(record['outcome'],flush=True)
