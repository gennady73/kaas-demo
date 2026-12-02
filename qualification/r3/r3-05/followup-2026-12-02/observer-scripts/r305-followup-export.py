sp=json.loads(oc(['get','pods','-n','kaas-demo','-l','kaas.example.com/r2-component=evidence','-o','json']).stdout)['items'];assert len(sp)==1
code='''import io,tarfile,pathlib,sys,json,hashlib
root=pathlib.Path('/var/lib/r2/r3data');run='r3-payload-q05-20261202q1';buffer=io.BytesIO();manifest=[]
with tarfile.open(fileobj=buffer,mode='w:gz')as tar:
 for role in ['A1','A2','Bp','Ac','Bc']:
  p=root/(run+'-'+role+'.jsonl')
  if not p.is_file():manifest.append({'role':role,'missing':True});continue
  assert not p.is_symlink();raw=p.read_bytes();assert len(raw)<16777216
  info=tarfile.TarInfo(role+'.jsonl');info.size=len(raw);info.mode=384;tar.addfile(info,io.BytesIO(raw));manifest.append({'role':role,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
 raw=json.dumps(manifest).encode();info=tarfile.TarInfo('export.json');info.size=len(raw);tar.addfile(info,io.BytesIO(raw))
raw=buffer.getvalue();assert len(raw)<16777216;sys.stdout.buffer.write(raw)
'''
p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=30s','exec','-n','kaas-demo',sp[0]['metadata']['name'],'--','python3','-c',code],env=ENV,capture_output=True,pass_fds=(fd,),timeout=45);assert p.returncode==0
import io,tarfile
with tarfile.open(fileobj=io.BytesIO(p.stdout),mode='r:gz')as tar:
 assert set(tar.getnames())<=set(['A1.jsonl','A2.jsonl','Bp.jsonl','Ac.jsonl','Bc.jsonl','export.json'])
 for member in tar.getmembers():assert member.isfile();(E/member.name).write_bytes(tar.extractfile(member).read())
(E/'export-receipt.json').write_text(json.dumps({'export_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'existing_sink':meta(sp[0]),'archive_sha256':hashlib.sha256(p.stdout).hexdigest(),'archive_bytes':len(p.stdout),'method':'one read-only exec; metadata journals only','minimum_sandbox_retention_days':7,'raw_message_values_exported':False},indent=2)+'\n');print('R305_JOURNALS_EXPORTED',len(p.stdout),flush=True)
