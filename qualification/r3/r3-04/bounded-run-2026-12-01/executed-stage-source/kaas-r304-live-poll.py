name='kaas-r304-payload-20261201-1646';j=get('job','kaas-demo',name);ps=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+name,'-o','json']).stdout)['items'];assert len(ps)<=1,'MORE_THAN_ONE_CLIENT_POD'
summary={'job':meta(j),'job_status':j.get('status',{}),'Pods':[{'metadata':meta(p),'status':p['status']}for p in ps]};(E/'client-lifecycle-latest.json').write_text(json.dumps(summary,indent=2)+'\n');print('PAYLOAD_JOB',j.get('status',{}),[(p['metadata']['name'],p['status']['phase'])for p in ps],flush=True)
if ps and ps[0]['status']['phase']in ['Succeeded','Failed']:
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=15s','logs','job/'+name,'-n','kaas-demo'],env=ENV,capture_output=True,pass_fds=(fd,),timeout=20);assert p.returncode==0
 log=p.stdout.decode();assert 'sha256~'not in log;(E/'client.log').write_text(log);print(log[-2200:],flush=True)
