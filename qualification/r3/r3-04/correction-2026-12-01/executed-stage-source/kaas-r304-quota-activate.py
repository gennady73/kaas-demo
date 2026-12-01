PUB=(O/'published-commit.txt').read_text().strip();assert len(PUB)==40
assert jobs()==json.loads((O/'four-Jobs-before.json').read_text())
def patch_app(name,patch,label):
 assert name in ['kaas-sbx-tenants-a','kaas-sbx-tenants-b']
 raw=json.dumps(patch).encode();args=['patch','application',name,'-n','openshift-gitops','--type=json','--patch-file=/dev/stdin','-o','json']
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s']+args,input=raw,env=ENV,capture_output=True,pass_fds=(fd,),timeout=20)
 save(label+'-request',{'name':name,'patch':patch,'exit_code':p.returncode})
 assert p.returncode==0,'ARGO_PATCH_FAILED';a=json.loads(p.stdout);save(label+'-result',{'metadata':meta(a),'spec':a['spec'],'status':a.get('status',{})});return a
for suffix in ['a','b']:
 name='kaas-sbx-tenants-'+suffix;a=get('application','openshift-gitops',name);assert not a['spec'].get('syncPolicy',{}).get('automated')and not a.get('operation')
 assert a['spec']['source']['repoURL']=='https://github.com/gennady73/kaas-demo.git'and a['spec']['source']['path']=='environments/sandbox-tenants/'+suffix
 assert a['spec']['source']['targetRevision']=='3211df93ae40d7d6f47c6334966ae6d1f658fee7'
 patch_app(name,[{'op':'test','path':'/metadata/uid','value':a['metadata']['uid']},{'op':'test','path':'/metadata/resourceVersion','value':a['metadata']['resourceVersion']},{'op':'test','path':'/spec/source/targetRevision','value':a['spec']['source']['targetRevision']},{'op':'replace','path':'/spec/source/targetRevision','value':PUB}],suffix+'-pin')
print('BOTH_APPS_PINNED_MANUAL_SYNC_NOT_YET_REQUESTED',PUB,flush=True)
