run='r3-payload-20261201-1646';assert json.loads((E/'runtime.json').read_text())['profile']['run_id']==run
# Read-only export from the existing trusted sink/PVC, never from credential mounts.
sp=json.loads(oc(['get','pods','-n','kaas-demo','-l','kaas.example.com/r2-component=evidence','-o','json']).stdout)['items'];assert len(sp)==1 and sp[0]['status']['phase']=='Running';sinkname=sp[0]['metadata']['name']
exports=[]
for suffix in ['.jsonl','.completion.json']:
 path='/var/lib/r2/r3data/'+run+suffix
 args=['exec','-n','kaas-demo',sinkname,'--','python3','-c','import pathlib,sys;p=pathlib.Path(sys.argv[1]);b=p.read_bytes();assert len(b)<=67108864;sys.stdout.buffer.write(b)',path]
 p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=20s']+args,env=ENV,capture_output=True,pass_fds=(fd,),timeout=25)
 if p.returncode:
  (E/'export-failure.json').write_text(json.dumps({'path':path,'exit_code':p.returncode,'reason':'READ_ONLY_FILE_EXPORT_FAILED','raw_stderr_retained':False},indent=2)+'\n');raise RuntimeError('READ_ONLY_EXPORT_FAILED')
 name='journal.jsonl'if suffix=='.jsonl'else'completion.json';(E/name).write_bytes(p.stdout);exports.append({'file':name,'path':path,'bytes':len(p.stdout),'sha256':hashlib.sha256(p.stdout).hexdigest(),'existing_sink':meta(sp[0]),'mode':'read-only exec exact file; no Secret or topic IO'})
(E/'export-receipt.json').write_text(json.dumps({'export_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':exports,'minimum_sandbox_retention_days':7,'second_copy':'Shared kaas-solution workspace'},indent=2)+'\n');print('JOURNAL_AND_COMPLETION_EXPORTED',flush=True)
