a=get(APP);save('operation-current',a);assert not a.get('operation')
# Dry-run validation diagnoses the rejected request without starting a sync.
patch=[{'op':'test','path':'/metadata/uid','value':a['metadata']['uid']},{'op':'test','path':'/spec','value':a['spec']},{'op':'add','path':'/operation','value':operation}]
request=urllib.request.Request(base+APP+'?dryRun=All',headers={'Authorization':'Bearer '+token,'Content-Type':'application/json-patch+json'},method='PATCH',data=json.dumps(patch).encode())
try:
 with opener.open(request,timeout=20) as res:dry=json.load(res);save('operation-dry-run',{'status':res.status,'operation':dry.get('operation')});print('DRY_RUN_ACCEPTED',flush=True)
except urllib.error.HTTPError as e:
 error=json.loads(e.read());save('operation-api-validation-error',error);print(json.dumps(error),flush=True)
