assert globals().get('A_QUOTA_READY')is True
suffix='b';name='kaas-sbx-tenants-'+suffix;a=get('application','openshift-gitops',name)
assert a['spec']['source']['targetRevision']==PUB and not a['spec'].get('syncPolicy',{}).get('automated')and not a.get('operation')
assert a['status']['sync']['revision']==PUB and a['status']['sync']['status']=='OutOfSync'
changed=[r for r in a['status']['resources']if r.get('status')!='Synced'];assert len(changed)==1 and changed[0]['kind']=='KafkaUser'and changed[0]['name']=='kaas-sbx-'+suffix+'-consumer'
operation={'initiatedBy':{'username':'admin'},'retry':{'limit':0},'sync':{'revision':PUB,'prune':False,'syncStrategy':{'apply':{'force':False}},'syncOptions':['FailOnSharedResource=true'],'resources':[{'group':'kafka.strimzi.io','kind':'KafkaUser','name':'kaas-sbx-'+suffix+'-consumer'}]}}
patch_app(name,[{'op':'test','path':'/metadata/uid','value':a['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':a['metadata']['resourceVersion']},{'op':'add','path':'/operation','value':operation}],suffix+'-quota-manual-sync');print('QUOTA_SYNC_SUBMITTED',suffix,flush=True)
