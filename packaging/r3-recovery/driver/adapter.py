"""Bounded oc adapter. Construction has no effects; default calls are disabled."""
import hashlib,json,re,subprocess,time,os
from pathlib import Path
import yaml
from audit import read,loads,plan_hash
from coordinator import require
def durable(path,raw):
    with Path(path).open('wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
    fd=os.open(str(Path(path).parent),os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
TARGET='kaas-dev-dual-role-1'
# No credential material or command lines are printed. Only identity hashes/PIDs.
PROCESS=r'''set -eu
[ "$(cat /proc/1/comm)" = tini ]
pids=$(cat /proc/1/task/1/children); set -- $pids; [ "$#" = 1 ]; p=$1
[ "$(cat /proc/$p/comm)" = java ]
tr '\000' '\n' < /proc/$p/cmdline | grep -F -x kafka.Kafka >/dev/null
printf '%s %s %s %s\n' "$p" "$(awk '{print $22}' /proc/$p/stat)" "$(sha256sum /proc/$p/cmdline | cut -d' ' -f1)" "$(awk '{print $22}' /proc/1/stat)"
'''
SIGNAL=r'''set -eu
[ "$(cat /proc/1/comm)" = tini ]
[ "$(cat /proc/$1/comm)" = java ]
[ "$(awk '{print $22}' /proc/$1/stat)" = "$2" ]
[ "$(sha256sum /proc/$1/cmdline | cut -d' ' -f1)" = "$3" ]
[ "$(awk '{print $22}' /proc/1/stat)" = "$4" ]
kill -TERM "$1"
printf 'R307_SIGNAL_SENT\n'
'''

class OCAdapter:
    def __init__(self,out,profile,enabled=False,runner=subprocess.run):
        self.out=Path(out);self.profile=profile;self.enabled=enabled;self.runner=runner;self.jobs=[];self.calls=[]
    def save(self,name,obj):
        path=self.out/(name+'.json');durable(path,(json.dumps(obj,indent=2)+'\n').encode());return path.name
    def call(self,args,data=None,check=True):
        require(self.enabled,'live adapter disabled')
        require(args[0]in ['get','create','logs','exec','patch'],'verb outside adapter')
        p=self.runner(['oc','--request-timeout=15s']+args,input=data,capture_output=True,timeout=25)
        # Exec scripts contain no credentials; redact bodies from operation inventory.
        self.calls.append({'verb':args[0],'arguments':args[:6]if args[0]=='exec'else args,'exit_code':p.returncode,'wall_unix_seconds':time.time()});self.save('operations',self.calls)
        if check:require(p.returncode==0,'oc operation failed: '+args[0])
        require(len(p.stdout)<8388608,'output bound')
        return p
    def get(self,kind,ns=None,name=None):
        require(kind not in ['secret','secrets'],'Secret reads prohibited')
        return loads(self.call(['get',kind]+([name]if name else[])+(['-n',ns]if ns else[])+['-o','json']).stdout)
    def inventory(self):
        pods=self.get('pods','kaas-kafka')['items'];pods=[p for p in pods if re.fullmatch(r'kaas-dev-dual-role-[012]',p['metadata']['name'])];require(len(pods)==3,'three brokers required')
        k=self.get('kafka','kaas-kafka','kaas-dev');users=self.get('kafkausers','kaas-kafka')['items'];topics=self.get('kafkatopics','kaas-kafka')['items'];pools=self.get('kafkanodepools','kaas-kafka')['items']
        for topic in ['kaas-sbx-a-events','kaas-sbx-b-events']:
            d=next(t for t in topics if t['metadata']['name']==topic);cfg=d['spec']['config'];require(d['spec']['partitions']==1 and d['spec']['replicas']==2 and cfg['retention.ms']==21600000 and cfg['min.insync.replicas']==2 and cfg['cleanup.policy']=='delete','topic policy')
            require(str(cfg.get('retention.bytes',k['spec']['kafka'].get('config',{}).get('log.retention.bytes',-1)))=='-1','size-expiry policy not covered')
            require(d['status']['observedGeneration']==d['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in d['status']['conditions']),'topic not reconciled')
        require(len(pools)==1 and set(pools[0]['spec']['roles'])=={'broker','controller'} and pools[0]['spec']['replicas']==3,'dual role topology')
        nodes={n['metadata']['name']:n for n in self.get('nodes')['items']}
        ready=k['status'].get('observedGeneration')==k['metadata']['generation']and any(c['type']=='Ready'and c['status']=='True'for c in k['status'].get('conditions',[]));brokers={};controllers=0
        for p in pods:
            name=p['metadata']['name'];node=nodes[p['spec']['nodeName']];conditions={c['type']:c['status']for c in node['status']['conditions']};ready=ready and conditions.get('Ready')=='True' and all(conditions.get(c)!='True'for c in ['DiskPressure','MemoryPressure','PIDPressure']);require(p['spec'].get('restartPolicy','Always')=='Always','container restart policy');c=next(c for c in p['status']['containerStatuses']if c['name']=='kafka');vol=next(v['persistentVolumeClaim']['claimName']for v in p['spec']['volumes']if v['name']=='data');pvc=self.get('pvc','kaas-kafka',vol);pv=self.get('pv',name=pvc['spec']['volumeName'])
            require(pvc['status']['phase']=='Bound','PVC unbound');ready=ready and c['ready']
            brokers[name]={'uid':p['metadata']['uid'],'node':p['spec']['nodeName'],'node_uid':node['metadata']['uid'],'image':next(x['image']for x in p['spec']['containers']if x['name']=='kafka'),'image_id':c.get('imageID',''),'container_ready':c['ready'],'container_id':c.get('containerID',''),'restarts':c['restartCount'],'pvc_uid':pvc['metadata']['uid'],'pv_uid':pv['metadata']['uid'],'volume_hash':hashlib.sha256(json.dumps(pv['spec'],sort_keys=True).encode()).hexdigest()}
            metrics=self.call(['get','--raw','/api/v1/namespaces/kaas-kafka/pods/'+name+':9404/proxy/metrics'],check=False)
            if metrics.returncode:ready=False;continue
            samples={l.split()[0]:float(l.split()[1])for l in metrics.stdout.decode().splitlines()if l.startswith(('jmx_scrape_error ','kafka_server_replicamanager_','kafka_controller_kafkacontroller_'))}
            names=['kafka_server_replicamanager_underreplicatedpartitions','kafka_server_replicamanager_underminisrpartitioncount','kafka_server_replicamanager_offlinereplicacount','kafka_controller_kafkacontroller_offlinepartitionscount','jmx_scrape_error']
            ready=ready and all(samples.get(n)==0 for n in names)
            active=samples.get('kafka_controller_kafkacontroller_activecontrollercount');ready=ready and active in [0,1];controllers+=active or 0
            if name==TARGET:require(active==0,'selected broker became active controller')
        ready=ready and controllers==1
        jobs={}
        for ns in ['kaas-demo','kaas-kafka']:
            for j in self.get('jobs',ns)['items']:jobs[ns+'/'+j['metadata']['name']]={'uid':j['metadata']['uid'],'rv':j['metadata']['resourceVersion'],'suspend':j['spec'].get('suspend',False),'active':j.get('status',{}).get('active',0)}
        for name in ['kaas-r2-native-client','kaas-r2-native-client-02e2e2f-r2','kaas-r2-native-client-351528d-r2','kaas-r2-native-client-05a3f2d-r2']:require(jobs['kaas-demo/'+name]['suspend']is True,'original client unheld')
        return {'ready':bool(ready),'active_jobs':sum(j['active']for j in jobs.values()),'brokers':brokers,'jobs':jobs,'configuration':{'kafka':k['spec'],'pools':sorted([x['spec']for x in pools],key=str),'users':{u['metadata']['name']:u['spec']for u in users},'topics':{t['metadata']['name']:t['spec']for t in topics}}}
    def verify_pinned(self):
        require(self.enabled,'live adapter disabled');raw=(HERE/'implementation-lock.json').read_bytes();require(getattr(self,'expected_lock',None)==hashlib.sha256(raw).hexdigest(),'approved source lock changed')
        for name,digest in loads(raw).items():require(hashlib.sha256((REPO/name).read_bytes()).hexdigest()==digest,'source drift before phase/fault')
    def bind_process(self):
        self.verify_pinned();pod=self.get('pod','kaas-kafka',TARGET);p=self.call(['exec','-n','kaas-kafka',TARGET,'-c','kafka','--','/bin/sh','-c',PROCESS]);values=p.stdout.decode().strip().split();require(len(values)==4 and all(re.fullmatch(r'[0-9]+',values[i])for i in [0,1,3])and re.fullmatch(r'[a-f0-9]{64}',values[2]),'process identity')
        return {'pod_uid':pod['metadata']['uid'],'container_id':next(c['containerID']for c in pod['status']['containerStatuses']if c['name']=='kafka'),'process':values,'captured_monotonic':time.monotonic()}
    def signal(self,binding):
        v=binding['process'];require(len(v)==4 and all(isinstance(x,str)for x in v) and all(re.fullmatch(r'[0-9]+',v[i])for i in [0,1,3]) and int(v[0])>1 and re.fullmatch(r'[a-f0-9]{64}',v[2]),'invalid signal binding')
        self.verify_pinned();require(getattr(self,'deadline',0)>time.time(),'fault approval window expired')
        pod=self.get('pod','kaas-kafka',TARGET);require(pod['metadata']['uid']==binding['pod_uid']and next(c['containerID']for c in pod['status']['containerStatuses']if c['name']=='kafka')==binding['container_id'],'fault target drift')
        require(time.monotonic()-binding['captured_monotonic']<=15 and self.deadline>time.time(),'process binding or approval expired')
        try:p=self.call(['exec','-n','kaas-kafka',TARGET,'-c','kafka','--','/bin/sh','-c',SIGNAL,'r307',*binding['process']],check=False)
        except subprocess.TimeoutExpired:return {'exit_code':None,'signal_marker':False,'outcome':'UNCERTAIN_NEVER_RETRY'}
        return {'exit_code':p.returncode,'signal_marker':b'R307_SIGNAL_SENT'in p.stdout,'outcome':'ACCEPTED'if p.returncode==0 and b'R307_SIGNAL_SENT'in p.stdout else'UNCERTAIN_NEVER_RETRY'}
    def phase(self,plan,phase,tag):
        self.verify_pinned();D=self.out/tag;D.mkdir(exist_ok=False)
        bundle=render(plan,phase,tag)
        require(not self.call(['get','job',bundle[-1]['metadata']['name'],'-n','kaas-demo','--ignore-not-found','-o','name']).stdout.strip(),'Job already exists')
        self.jobs.append(bundle[-1]['metadata']['name'])
        # Durable proposed manifest survives a partial create; no re-create/retry path.
        runtime=loads(bundle[0]['data']['runtime.json']);runtime.update(execution_enabled=True,worker_start_ms=int(time.time()*1000));bundle[0]['data']['runtime.json']=json.dumps(runtime,indent=2)+'\n';bundle[-1]['spec']['suspend']=False
        (D/'executed.yaml').write_text(yaml.safe_dump_all(bundle,sort_keys=False));self.call(['create','-f','-','-o','name'],yaml.safe_dump_all(bundle,sort_keys=False).encode());installed=self.get('configmap','kaas-demo',bundle[0]['metadata']['name']);require(installed.get('immutable')is True and installed['data']==bundle[0]['data'],'installed source mismatch');self.save(tag+'-source-receipt',{'uid':installed['metadata']['uid'],'data_sha256':{n:hashlib.sha256(v.encode()).hexdigest()for n,v in installed['data'].items()}});started=time.monotonic()
        while True:
            j=self.get('job','kaas-demo',self.jobs[-1])
            if j.get('status',{}).get('succeeded'):break
            require(not j.get('status',{}).get('failed'),'worker failed');require(time.monotonic()-started<140,'worker deadline containment review');time.sleep(2)
        pods=self.get('pods','kaas-demo')['items'];pod=next(p for p in pods if p['metadata'].get('labels',{}).get('job-name')==self.jobs[-1]);cs=pod['status']['containerStatuses'];require(len(cs)==1 and cs[0]['state']['terminated']['exitCode']==0 and cs[0]['imageID'].endswith(IMAGE.split('@')[1]),'terminal image/exit')
        self.save(tag+'-lifecycle',{'job':j,'pod':pod});log=self.call(['logs','job/'+self.jobs[-1],'-n','kaas-demo']).stdout.decode();require('sha256~'not in log,'log secret marker');(D/'client.log').write_text(log)
        messages=[]
        for line in log.splitlines():
            match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',line)
            if match:messages.append(loads(match.group(1)))
        self.hold_one(self.jobs[-1])
        if phase=='inspect':
            observed=[loads(x.split(' ',1)[1])for x in messages if x.startswith('R307_OFFSETS ')];require(len(observed)==1,'offset observation');return observed[0]
        results=[loads(x.split(' ',1)[1])for x in messages if x.startswith('R307_RESULT ')];durable(D/'results.json',(json.dumps(results,indent=2)+'\n').encode())
        sink=next(p for p in self.get('pods','kaas-demo')['items']if p['metadata'].get('labels',{}).get('kaas.example.com/r2-component')=='evidence')
        # Strict fixed file names; native already used O_EXCL and fsync at creation.
        for tenant in ['a','b']:
            name=plan['run_id']+'-'+phase+'-'+tenant+'.jsonl'
            code="import pathlib,sys; p=pathlib.Path('/var/lib/r2/r3data')/sys.argv[1]; assert not p.is_symlink(); b=p.read_bytes(); assert len(b)<1048576; sys.stdout.buffer.write(b)"
            raw=self.call(['exec','-n','kaas-demo',sink['metadata']['name'],'--','python3','-c',code,name]).stdout;durable(D/(tenant+'.jsonl'),raw)
        return D
    def metadata(self,p,tag):return self.phase(p,'inspect','inspect-'+tag)
    def worker(self,p,phase):return self.phase(p,phase,phase)
    def hold_one(self,name):
        j=self.get('job','kaas-demo',name);require(j.get('status',{}).get('active',0)==0 and any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[])),'active Job not manually suspended/deleted')
        if j['spec'].get('suspend')is True:return
        patch={'metadata':{'resourceVersion':j['metadata']['resourceVersion']},'spec':{'suspend':True}}
        result=loads(self.call(['patch','job',name,'-n','kaas-demo','--type=merge','-p',json.dumps(patch),'-o','json']).stdout);require(result['spec']['suspend']is True,'hold failed')
    def hold_terminal(self):
        for name in self.jobs:self.hold_one(name)

IMAGE='image-registry.openshift-image-registry.svc:5000/kaas-demo/kaas-r304-runner@sha256:02c732c28fcc233d5ae2f3a9de8f76662cfbd8960ebe9bf172bb33528410bcfb'
BINARY='80f9bc5ea69af70e5e8acb2290d2a909bac53a3c7f7fedfdee3f197679dd1858'
def render(p,phase,tag):
    require(phase in ['inspect','seed','recover'],'phase');require(re.fullmatch(r'[a-z0-9-]{1,24}',tag),'tag')
    run=p['run_id'].removeprefix('r3-payload-');require(re.fullmatch(r'[A-Za-z0-9_-]{1,25}',run),'run identity');name='kaas-r307-'+run.lower().replace('_','-')+'-'+tag
    files={n:(HERE/n).read_text()for n in ['core.mjs','worker.js','launcher.py','inspect.js']}
    source=REPO/'qualification/r3/r3-05/followup-2026-12-02/executed-source'
    files.update({n:(source/n).read_text()for n in ['Topology.java','log4j2.properties']});manifest=json.dumps({n:hashlib.sha256(v.encode()).hexdigest()for n,v in files.items()},indent=2)+'\n';raw=json.dumps(p,indent=2)+'\n'
    runtime={'execution_enabled':False,'phase':phase,'worker_start_ms':None,'deletion_enabled':False,'external_notifications_enabled':False,'binary_sha256':BINARY,'plan_sha256':hashlib.sha256(raw.encode()).hexdigest(),'sources_sha256':hashlib.sha256(manifest.encode()).hexdigest()}
    # Render is disabled by default; live phase() supplies the ephemeral arm below.
    cm={'apiVersion':'v1','kind':'ConfigMap','metadata':{'name':name,'namespace':'kaas-demo'},'immutable':True,'data':{'plan.json':raw,'runtime.json':json.dumps(runtime,indent=2)+'\n','sources.json':manifest,**files}}
    template=list(yaml.safe_load_all((REPO/'packaging/r3-quota/client.disabled.yaml').read_text()))[-1];template['metadata']['name']=name;template['metadata']['labels']['kaas.example.com/r3-case']='R3-07';template['metadata']['labels']['kaas.example.com/purpose']='bounded-recovery';template['spec']['suspend']=True;template['spec']['activeDeadlineSeconds']=120;template['spec']['template']['metadata']['labels']['kaas.example.com/r3-case']='R3-07'
    spec=template['spec']['template']['spec'];spec['terminationGracePeriodSeconds']=3;spec['containers'][0]['command']=['python3','/recovery/launcher.py'];spec['containers'][0]['image']=IMAGE
    spec['containers'][0]['volumeMounts']=[v for v in spec['containers'][0]['volumeMounts']if v['name']not in ['quota','arming']]+[{'name':'recovery','mountPath':'/recovery','readOnly':True}];spec['volumes']=[v for v in spec['volumes']if v['name']not in ['quota','arming']]+[{'name':'recovery','configMap':{'name':name}}]
    return [cm,template]
