assert jobs()==before_jobs
a=get(APP);assert a['spec']==yaml.safe_load((P/'forward/application.yaml.disabled').read_text())['spec'];assert not a.get('operation');assert a['status']['sync']['status']=='OutOfSync'
# Full spec is checked locally; UID+fresh resourceVersion atomically protect that
# exact snapshot. API dry-run isolated rejection to nested /spec test, not operation.
patch=[{'op':'test','path':'/metadata/uid','value':a['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':a['metadata']['resourceVersion']},{'op':'add','path':'/operation','value':operation}]
save('manual-sync-uid-rv-request',patch);changed=json.loads(req(APP,'PATCH',patch));save('manual-sync-response',changed);activation_start=time.monotonic();print('CONFIGMAP_ONLY_MANUAL_SYNC_ACCEPTED',flush=True)
