assert not live_started
u=get('kafkauser','kaas-kafka',USER);assert u['spec']==user_expected['spec'] and u['status'].get('observedGeneration')==u['metadata']['generation'] and any(c['type']=='Ready'and c['status']=='True'for c in u['status']['conditions'])
assert get('kafkauser','kaas-kafka','kaas-sbx-a-producer')['spec']==json.loads((O/'tenant-user.json').read_text())['spec']
appnow=get('application','openshift-gitops',APP);assert appnow['spec']==app['spec'] and not appnow.get('operation') and appnow['status']['sync']['revision']==RESOURCE_PIN and appnow['status']['sync']['status']=='Synced'
save('observer-prestart',{'observer_current_ready':True,'tenant_spec_unchanged':True,'application_Synced':True,'manual_sync_preserved':True,'no_pending_operation':True})
print('Observer and tenant final prestart checks passed',flush=True)
