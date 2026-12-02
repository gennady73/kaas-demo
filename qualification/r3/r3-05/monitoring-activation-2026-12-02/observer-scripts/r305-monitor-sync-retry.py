a=get(APP);save('application-after-rejected-operation',a);assert not a.get('operation');assert a['status']['sync']['status']=='OutOfSync';assert a['spec']==yaml.safe_load((P/'forward/application.yaml.disabled').read_text())['spec']
# First request was HTTP422, so no operation was accepted. Refresh resourceVersion
# immediately before submitting the same bounded operation, without intervening reads.
patch=[{'op':'test','path':'/metadata/uid','value':a['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':a['metadata']['resourceVersion']},{'op':'test','path':'/spec','value':a['spec']},{'op':'add','path':'/operation','value':operation}]
save('manual-sync-refreshed-request',patch)
try:
 changed=json.loads(req(APP,'PATCH',patch));save('manual-sync-response',changed);activation_start=time.monotonic();print('CONFIGMAP_ONLY_MANUAL_SYNC_ACCEPTED',flush=True)
except RuntimeError:
 save('operation-rejection',{'reason':'HTTP422; no operation accepted; resourceVersion may have advanced during readiness reads'});raise
