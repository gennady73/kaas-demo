# Only inspect API objects, public CA material and permission decisions.
all_jobs=[]
for ns in ['kaas-demo','kaas-kafka']:
 for j in get('jobs',ns)['items']:all_jobs.append({'namespace':ns,'name':j['metadata']['name'],'uid':j['metadata']['uid'],'resourceVersion':j['metadata']['resourceVersion'],'suspend':j['spec'].get('suspend',False),'active':j.get('status',{}).get('active',0)})
assert all(j['active']==0 for j in all_jobs);save('all-jobs-before',all_jobs)
app=get('application','openshift-gitops','kaas-demo-observability');expected=yaml.safe_load((G/'packaging/r3-quota-metrics/activation/forward/application.yaml.disabled').read_text())['spec'];assert app['spec']==expected and app['status']['sync']['status']=='Synced'and app['status']['health']['status']=='Healthy';save('observability-source',{'metadata':meta(app),'spec':app['spec'],'status':{k:app['status'].get(k)for k in ['sync','health','conditions']}})
claims=[]
for name in ['data-kaas-dev-dual-role-0','data-kaas-dev-dual-role-1','data-kaas-dev-dual-role-2']:
 p=get('pvc','kaas-kafka',name);v=get('pv',None,p['spec']['volumeName']);claims.append({'claim':meta(p),'phase':p['status'].get('phase'),'storageClassName':p['spec'].get('storageClassName'),'capacity':p['status'].get('capacity'),'volumeMode':p['spec'].get('volumeMode'),'volume_name':v['metadata']['name'],'volume_uid':v['metadata']['uid'],'driver':v['spec'].get('csi',{}).get('driver'),'volume_spec_sha256':hashlib.sha256(json.dumps(v['spec'],sort_keys=True).encode()).hexdigest(),'reclaimPolicy':v['spec'].get('persistentVolumeReclaimPolicy')})
save('storage-bindings',claims)
pvc=get('pvc','kaas-demo','kaas-r2-native-evidence');sink=[p for p in get('pods','kaas-demo')['items']if p['metadata'].get('labels',{}).get('kaas.example.com/r2-component')=='evidence'];assert pvc['status']['phase']=='Bound'and len(sink)==1 and all(c['ready']for c in sink[0]['status']['containerStatuses']);save('evidence-service',{'PVC':meta(pvc),'capacity':pvc['status'].get('capacity'),'pod':meta(sink[0]),'containers':[{'name':c['name'],'ready':c['ready'],'restartCount':c['restartCount'],'imageID':c['imageID']}for c in sink[0]['status']['containerStatuses']]})
sa=get('serviceaccount','kaas-demo','kaas-r2-harness');namespace=get('namespace',None,'kaas-demo');uidrange=namespace['metadata']['annotations'].get('openshift.io/sa.scc.uid-range');save('worker-namespace-serviceaccount',{'serviceaccount':meta(sa),'namespace':meta(namespace),'uid_range':uidrange,'supplemental_groups':namespace['metadata']['annotations'].get('openshift.io/sa.scc.supplemental-groups'),'worker_runAsUser':1000770000});assert uidrange and int(uidrange.split('/')[0])<=1000770000<int(uidrange.split('/')[0])+int(uidrange.split('/')[1])
permissions=[]
for verb,resource,ns in [('get','pods','kaas-kafka'),('create','pods/exec','kaas-kafka'),('get','persistentvolumes',None),('create','jobs.batch','kaas-demo'),('patch','jobs.batch','kaas-demo'),('create','configmaps','kaas-demo'),('get','pods/log','kaas-demo'),('create','pods/exec','kaas-demo')]:
 p=oc(['auth','can-i',verb,resource]+(['-n',ns]if ns else[]));answer=p.stdout.decode().strip();permissions.append({'verb':verb,'resource':resource,'namespace':ns,'allowed':answer=='yes'});assert answer=='yes'
save('permissions',permissions)
# PartialObjectMetadata ensures Secret values are never requested/read/exported.
context=ssl.create_default_context(cafile=str(R/'config/environments/certificates/ocp-rddgh-api-ca.crt'));http=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=context))
secret_rows=[]
for name in ['kaas-sbx-a-producer','kaas-sbx-a-consumer','kaas-sbx-b-producer','kaas-sbx-b-consumer']:
 url='https://api.ocp.rddgh.sandbox3088.opentlc.com:6443/api/v1/namespaces/kaas-demo/secrets/'+name
 request=urllib.request.Request(url,headers={'Authorization':'Bearer '+session_token,'Accept':'application/json;as=PartialObjectMetadata;g=meta.k8s.io;v=v1'})
 with http.open(request,timeout=15)as response:d=json.load(response)
 assert d['kind']=='PartialObjectMetadata'and 'data'not in d;secret_rows.append({'metadata':meta(d),'values_requested':False})
save('credential-delivery-metadata',secret_rows)
ca=get('configmap','kaas-demo','kaas-r2-cluster-ca');raw=ca['data']['ca.crt'].encode();p=subprocess.run(['openssl','x509','-noout','-dates','-fingerprint','-sha256','-checkend','1800'],input=raw,capture_output=True);assert p.returncode==0;save('public-CA-validity',{'metadata':meta(ca),'ca_sha256':hashlib.sha256(raw).hexdigest(),'openssl':p.stdout.decode().splitlines(),'public_certificate_only':True})
save('details-result',{'all_jobs':len(all_jobs),'held_jobs':sum(j['suspend']for j in all_jobs),'active_jobs':0,'storage_bindings':len(claims),'credential_metadata_only':len(secret_rows),'namespace_uid_matches_worker':True,'permissions_checked':len(permissions),'no_client_connection_or_offset_probe_performed':True});print('DETAIL_READINESS_PASS',len(all_jobs),'Jobs',len(permissions),'permissions',flush=True)
