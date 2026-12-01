name=globals().get('R305_JOB','kaas-r305-quota-20261201a');j=get('job','kaas-demo',name);ps=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+name,'-o','json']).stdout)['items'];assert len(ps)<=1;E=G/'qualification/r3/r3-05/run-2026-12-01';(E/'lifecycle-latest.json').write_text(json.dumps({'job':meta(j),'job_status':j.get('status',{}),'Pods':[{'metadata':meta(p),'status':p['status']}for p in ps]},indent=2)+'\n');terminal=bool(ps and ps[0]['status']['phase']in ['Succeeded','Failed']);print('R305_PHASE',[(p['metadata']['name'],p['status']['phase'])for p in ps],flush=True)
args=['logs','job/'+name,'-n','kaas-demo']+([]if terminal else['--tail=8'])
p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=20s']+args,env=ENV,capture_output=True,pass_fds=(fd,),timeout=25)
if p.returncode==0:
 assert len(p.stdout)<8388608;log=p.stdout.decode();assert 'sha256~'not in log
 if terminal:(E/'client.log').write_text(log)
 else:(E/'interim-tail.log').write_text(log)
 print(log[-2500:]if terminal else log[-1000:],flush=True)
