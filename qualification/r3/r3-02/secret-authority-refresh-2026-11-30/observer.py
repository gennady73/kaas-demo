P=G/'qualification/r3/r3-02/secret-authority-refresh-2026-11-30';P.mkdir(parents=True,exist_ok=True)
sa_name='kaas-r3-kca-v2-r1';sa=get('serviceaccount','kaas-demo',sa_name);sa_identity='system:serviceaccount:kaas-demo:'+sa_name
checks=[]
for verb,resource in [('get','secrets'),('list','secrets'),('create','secrets'),('create','pods'),('create','pods/exec'),('create','jobs.batch'),('patch','deployments.apps'),('create','roles.rbac.authorization.k8s.io'),('create','rolebindings.rbac.authorization.k8s.io'),('create','serviceaccounts/token')]:
 p=oc(['auth','can-i',verb,resource,'-n','kaas-demo','--as='+sa_identity],check=False)
 answer=p.stdout.decode().strip()
 if p.returncode not in [0,1] or answer not in ['yes','no']:raise RuntimeError('permission_review_error')
 checks.append({'subject':sa_identity,'verb':verb,'resource':resource,'namespace':'kaas-demo','allowed':answer=='yes','exit_code':p.returncode})
for verb,resource in [('get','secrets'),('create','pods')]:
 p=oc(['auth','can-i',verb,resource,'-n','kaas-demo'],check=False)
 answer=p.stdout.decode().strip()
 if p.returncode!=0 or answer!='yes':raise RuntimeError('admin_positive_control_failed')
 checks.append({'subject':'current admin','verb':verb,'resource':resource,'namespace':'kaas-demo','allowed':True,'exit_code':p.returncode})
p=oc(['auth','can-i','get','/version','--as='+sa_identity],check=False)
if p.returncode!=0 or p.stdout.decode().strip()!='yes':raise RuntimeError('discovery_positive_control_failed')
checks.append({'subject':sa_identity,'verb':'get','non_resource_URL':'/version','allowed':True,'exit_code':p.returncode})
result={'status':'SCOPED_SA_AUTHORIZATION_PASS' if not any(x['allowed'] for x in checks[:10]) else 'UNEXPECTED_SA_GRANT_STOP','observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_commit':PIN,'subject':sa_identity,'SA_UID':sa['metadata']['uid'],'SA_automountServiceAccountToken':sa.get('automountServiceAccountToken'),'pod_automountServiceAccountToken':False,'checks':checks,'negative_effective_grants_checked':10,'positive_controls_checked':3,'authorization_API_only':True,'resource_operations_attempted':0,'credentials_read':0,'tokens_created':0,'jobs_changed':0,'Kafka_requests':0,'topic_bytes':0,'full_SECRET_acceptance':'OPEN: tokenless probe SA scope only; does not model every tenant human/service principal or validate admission bypasses','stop_conditions':['Any unexpected allowed protected action','Missing positive control','API error or ambiguous permission output']}
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
assert result['status']=='SCOPED_SA_AUTHORIZATION_PASS'
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text())
print('Independent SECRET scoped SA grants: 10 denied / 3 positive controls; full case remains OPEN',flush=True)
