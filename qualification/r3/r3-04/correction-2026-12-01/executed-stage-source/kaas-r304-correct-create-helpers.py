def create_objects(raw,label):
 for d in yaml.safe_load_all(raw):
  assert d['metadata']['namespace']=='kaas-demo'and d['kind']in ['Job','ConfigMap']and d['metadata']['name'].startswith('kaas-r304-')
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=20s','create','-f','-','-o','name'],input=raw,env=ENV,capture_output=True,pass_fds=(fd,),timeout=30)
 save(label,{'exit_code':p.returncode,'created':p.stdout.decode().splitlines(),'stderr':p.stderr.decode()[:500]});assert p.returncode==0,'NARROW_CREATE_FAILED';return p.stdout.decode()
def suspend_terminal(name):
 assert name.startswith('kaas-r304-')and name not in NAMES
 j=get('job','kaas-demo',name);assert j.get('status',{}).get('active',0)==0 and any(c['type']in ['Complete','Failed']and c['status']=='True'for c in j.get('status',{}).get('conditions',[]))
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','patch','job',name,'-n','kaas-demo','--type=merge','-p',json.dumps({'metadata':{'resourceVersion':j['metadata']['resourceVersion']},'spec':{'suspend':True}}),'-o','json'],env=ENV,capture_output=True,pass_fds=(fd,),timeout=20);assert p.returncode==0
 return json.loads(p.stdout)
def read_job(name,where):
 j=get('job','kaas-demo',name);ps=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+name,'-o','json']).stdout)['items'];assert len(ps)<=1
 d={'job':meta(j),'job_status':j.get('status',{}),'Pods':[{'metadata':meta(p),'status':p['status']}for p in ps]};(where/'lifecycle-latest.json').write_text(json.dumps(d,indent=2)+'\n')
 terminal=bool(ps and ps[0]['status']['phase']in ['Succeeded','Failed'])
 if terminal:
  p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','logs','job/'+name,'-n','kaas-demo'],env=ENV,capture_output=True,pass_fds=(fd,),timeout=20);assert p.returncode==0
  log=p.stdout.decode();assert 'sha256~'not in log;(where/'client.log').write_text(log)
 print('JOB_PHASE',name,[(p['metadata']['name'],p['status']['phase'])for p in ps],flush=True);return j,ps,terminal
print('NARROW_HELPERS_READY',flush=True)
