a=get(APP);results=[]
for label,patch in [('uid',[{'op':'test','path':'/metadata/uid','value':a['metadata']['uid']}]),('spec',[{'op':'test','path':'/spec','value':a['spec']}]),('operation',[{'op':'add','path':'/operation','value':operation}])]:
 request=urllib.request.Request(base+APP+'?dryRun=All',headers={'Authorization':'Bearer '+token,'Content-Type':'application/json-patch+json'},method='PATCH',data=json.dumps(patch).encode())
 try:
  with opener.open(request,timeout=20) as res:obj=json.load(res);results.append({'check':label,'status':res.status})
 except urllib.error.HTTPError as e:results.append({'check':label,'status':e.code,'error':json.loads(e.read())})
save('operation-guard-diagnosis',results);print(json.dumps(results),flush=True)
