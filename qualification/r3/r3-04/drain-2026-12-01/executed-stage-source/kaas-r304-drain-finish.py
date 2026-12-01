result=json.loads((D/'runtime-result.json').read_text());assert result['status']=='ORIGINAL_FOUR_RECONCILED_REQUIRES_EXTERNAL_AUDIT'and result['received']==result['committed']==4 and result['produced']==0 and result['close_complete']is True
js=get('jobs','kaas-demo')['items'];assert next(j for j in js if j['metadata']['name']==DRAIN_JOB)['status'].get('succeeded')==1
sinkpods=json.loads(oc(['get','pods','-n','kaas-demo','-l','kaas.example.com/r2-component=evidence','-o','json']).stdout)['items'];assert len(sinkpods)==1
path='/var/lib/r2/r3data/'+result['drain_run_id']+'.jsonl'
p=subprocess.run(['/home/gunger/.local/bin/oc','--request-timeout=20s','exec','-n','kaas-demo',sinkpods[0]['metadata']['name'],'--','python3','-c','import pathlib,sys;b=pathlib.Path(sys.argv[1]).read_bytes();assert len(b)<1048576;sys.stdout.buffer.write(b)',path],env=ENV,capture_output=True,pass_fds=(fd,),timeout=25);assert p.returncode==0
seal=result['journal_seal'];assert len(p.stdout)==seal['bytes']and hashlib.sha256(p.stdout).hexdigest()==seal['sha256'];(D/'journal.jsonl').write_bytes(p.stdout)
(D/'export-receipt.json').write_text(json.dumps({'path':path,'bytes':len(p.stdout),'sha256':seal['sha256'],'existing_sink':meta(sinkpods[0]),'export_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seven_day_sandbox_custody':True,'raw_values_exported':False},indent=2)+'\n')
stop=suspend_terminal(DRAIN_JOB);(D/'stop-record.json').write_text(json.dumps({'metadata':meta(stop),'suspend':stop['spec']['suspend'],'active':stop.get('status',{}).get('active',0),'explicit_deletion':False},indent=2)+'\n')
assert jobs()==json.loads((O/'four-Jobs-before.json').read_text());print('DRAIN_JOURNAL_EXPORTED_JOB_SUSPENDED',flush=True)
