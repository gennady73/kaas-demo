name='kaas-r304-offset-before-20261201'
j=get('job','kaas-demo',name);ps=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+name,'-o','json']).stdout)['items'];print('METADATA_BEFORE',j.get('status',{}),[(p['metadata']['name'],p['status']['phase'])for p in ps],flush=True)
if j.get('status',{}).get('succeeded')==1:
 assert len(ps)==1
 log=buildcmd(['logs','job/'+name,'-n','kaas-demo'],timeout=20).decode();(E/'metadata-before.log').write_text(log)
 lines=[x.split('R304_METADATA ',1)[1]for x in log.splitlines()if 'R304_METADATA 'in x];assert len(lines)==1
 # k6 console quotes/escapes JSON in its structured log line.
 rawline=lines[0]
 if rawline.startswith('{\\"'):rawline=rawline.split('" source=console',1)[0].replace('\\"','"')
 else:rawline=rawline.split(' source=console',1)[0]
 decoder=json.JSONDecoder();initial,_=decoder.raw_decode(rawline)
 assert len(initial)==4
 for r in initial.values():assert r['members']==0 and(type(r['log_end'])is int)and (r['committed']==r['log_end']or r['committed']is None and r['log_start']==r['log_end'])
 (E/'initial-offsets.json').write_text(json.dumps(initial,indent=2)+'\n');(E/'metadata-before-lifecycle.json').write_text(json.dumps({'job':meta(j),'status':j['status'],'Pod':{'metadata':meta(ps[0]),'status':ps[0]['status']}},indent=2)+'\n');print('INITIAL_OFFSETS_READY',initial,flush=True)
