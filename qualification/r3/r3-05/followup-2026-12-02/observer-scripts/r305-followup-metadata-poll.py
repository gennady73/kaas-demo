name=globals().get('META_POST','kaas-r305-meta-before-20261202q1');j=get('job','kaas-demo',name);phase='after' if 'after' in name else 'before';save('metadata-'+phase+'-status',{'metadata':meta(j),'status':j.get('status',{})});print('METADATA_STATUS',j.get('status',{}),flush=True)
if j.get('status',{}).get('succeeded')==1:
 p=oc(['logs','job/'+name,'-n','kaas-demo']);log=p.stdout.decode();assert 'sha256~'not in log;(E/('metadata-'+phase+'.log')).write_text(log)
 import re
 topology=[json.loads(l.split('R305_TOPOLOGY ',1)[1])for l in log.splitlines() if l.startswith('R305_TOPOLOGY ')];assert len(topology)==4;save('topology-'+phase,topology)
 line=[x for x in log.splitlines()if'R304_METADATA 'in x];assert len(line)==1;match=re.search(r'msg=("(?:\\.|[^"\\])*") source=console',line[0]);offsets=json.loads(json.loads(match.group(1)).split('R304_METADATA ',1)[1]);save('offsets-'+phase,offsets);print('TOPOLOGY_OFFSETS',topology,offsets,flush=True)
