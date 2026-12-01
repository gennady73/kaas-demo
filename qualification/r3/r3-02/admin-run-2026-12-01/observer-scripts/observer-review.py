RESOURCE_PIN='a113d28508e967dfdf7d5cb15125f2fde370aeb3'
REG_PIN='58e30338cabd85ce9556ae6a2a11f5e3d631638c'
USER='kaas-r3-config-observer';APP=USER;PROJECT='kaas-r3-security-observer'
regpath='gitops/registration-candidates/r3-admin-observer/registration.yaml.disabled'
regraw=subprocess.check_output(['git','-C',str(G),'show',REG_PIN+':'+regpath])
assert regraw==(G/regpath).read_bytes()
registration=list(yaml.safe_load_all(regraw));project,app=registration
assert project['kind']=='AppProject' and project['metadata']['name']==PROJECT and app['metadata']['name']==APP
assert app['spec']['source']=={'repoURL':'https://github.com/gennady73/kaas-demo.git','targetRevision':RESOURCE_PIN,'path':'candidates/r3-admin-observer','directory':{'recurse':False,'include':'user.yaml'}}
assert 'automated' not in app['spec']['syncPolicy'] and app['spec']['syncPolicy']['retry']['limit']==0
assert project['spec']['namespaceResourceWhitelist']==[{'group':'kafka.strimzi.io','kind':'KafkaUser'}] and project['spec']['clusterResourceWhitelist']==[]
userraw=subprocess.check_output(['git','-C',str(G),'show',RESOURCE_PIN+':candidates/r3-admin-observer/user.yaml'])
assert userraw==(G/'candidates/r3-admin-observer/user.yaml').read_bytes()
user_expected=yaml.safe_load(userraw)
assert user_expected['spec']=={'authentication':{'type':'scram-sha-512'},'authorization':{'type':'simple','acls':[{'resource':{'type':'topic','name':'kaas-sbx-a-events','patternType':'literal'},'operations':['Describe','DescribeConfigs']}]}}
for kind,ns,name in [('appproject','openshift-gitops',PROJECT),('application','openshift-gitops',APP),('kafkauser','kaas-kafka',USER),('secret','kaas-kafka',USER),('secret','kaas-demo',USER)]:
 if get(kind,ns,name,optional=True)is not None:raise RuntimeError('observer_name_collision_'+kind+'_'+ns)
argocd=get('argocd','openshift-gitops','openshift-gitops');save('argocd-before',argocd)
controller=get('statefulset','openshift-gitops','openshift-gitops-application-controller');save('controller-before',controller)
assert controller['status'].get('readyReplicas',0)==controller['spec'].get('replicas',1)
controller_sa=controller['spec']['template']['spec']['serviceAccountName']
permissions=[]
for verb in ['get','list','watch','create','patch','update']:
 r=oc(['auth','can-i',verb,'kafkausers.kafka.strimzi.io','-n','kaas-kafka','--as=system:serviceaccount:openshift-gitops:'+controller_sa]).stdout.decode().strip();permissions.append({'controller_SA':controller_sa,'verb':verb,'resource':'kafkausers','namespace':'kaas-kafka','allowed':r=='yes'});assert r=='yes'
for verb,res,ns in [('create','appprojects.argoproj.io','openshift-gitops'),('create','applications.argoproj.io','openshift-gitops'),('patch','applications.argoproj.io','openshift-gitops'),('create','secrets','kaas-demo')]:
 assert oc(['auth','can-i',verb,res,'-n',ns]).stdout.decode().strip()=='yes'
save('observer-prerequisites',{'status':'PASS_EXACT_PINNED_ONE_USER_REVIEW','resource_commit':RESOURCE_PIN,'registration_commit':REG_PIN,'resource_sha256':hashlib.sha256(userraw).hexdigest(),'registration_sha256':hashlib.sha256(regraw).hexdigest(),'controller_permissions':permissions,'observer_source_spec':user_expected['spec'],'tenant_ACL_changes':False,'new_controller_grants':False,'automatic_sync':False,'prune':False,'force':False,'deletion':False,'topic_value_bytes':0})
print('Observer prerequisites passed: exact one-topic read-only ACL; existing controller permissions; no collisions',flush=True)
