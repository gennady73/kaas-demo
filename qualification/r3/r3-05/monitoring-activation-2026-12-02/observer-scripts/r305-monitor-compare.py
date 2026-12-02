a=get(APP);save('application-comparison',a)
s=a.get('status',{});print('COMPARISON',json.dumps({'sync':s.get('sync'),'health':s.get('health'),'conditions':s.get('conditions'),'resources':s.get('resources'),'reconciledAt':s.get('reconciledAt')}),flush=True)
