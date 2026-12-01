name=globals().get('R305_POST_JOB','kaas-r305-metadata-after-20261201');j=get('job','kaas-demo',name);print('R305_POST_METADATA_PHASE',j.get('status',{}),flush=True)
if j.get('status',{}).get('succeeded')==1:
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=20s','logs','job/'+name,'-n','kaas-demo'],env=ENV,capture_output=True,pass_fds=(fd,),timeout=30);assert p.returncode==0;log=p.stdout.decode();(E/'metadata-after.log').write_text(log)
 import re
 topology=[json.loads(x.split('R305_TOPOLOGY ',1)[1])for x in log.splitlines()if x.startswith('R305_TOPOLOGY ')];assert len(topology)==4;(E/'topology-after.json').write_text(json.dumps(topology,indent=2)+'\n')
 lines=[x for x in log.splitlines()if 'R304_METADATA 'in x];assert len(lines)==1;match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',lines[0]);offsets=json.loads(json.loads(match.group(1)).split('R304_METADATA ',1)[1]);assert len(offsets)==4;(E/'final-offsets.json').write_text(json.dumps(offsets,indent=2)+'\n');save('metadata-after-status',{'metadata':meta(j),'status':j['status']});print('R305_FINAL_OFFSETS',offsets,flush=True)
