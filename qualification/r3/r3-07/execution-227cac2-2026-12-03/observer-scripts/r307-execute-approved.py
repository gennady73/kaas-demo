assert before['ready'] and before['active_jobs']==0
runout=G/'qualification/r3/r3-07/run-r307-20261203a'
assert not runout.exists()
start=int(time.time()); end=start+1200
authority='Owner message 2026-12-03: Proceed with R3-07 from 227cac2: refresh readiness and the window, perform the single approved restart, reconcile messages and document results. Keep R3-08 and original Jobs suspended, deletion and external notifications disabled.'
save('execution-authority',{'reference':authority,'source_commit':'227cac2632bc53b62320420b8771d1360c479289','window_start_utc':datetime.datetime.fromtimestamp(start,datetime.timezone.utc).isoformat(),'window_end_utc':datetime.datetime.fromtimestamp(end,datetime.timezone.utc).isoformat(),'single_run_only':True,'no_automatic_retry':True,'original_jobs_held':True,'r3_08_suspended':True,'deletion_enabled':False,'external_notifications_enabled':False})
approval={'live_execution':True,'one_controlled_fault':True,'authority_reference':authority,'target_pod_uid':before['brokers'][adapter.TARGET]['uid'],'profile_sha256':hashlib.sha256(profile_path.read_bytes()).hexdigest(),'implementation_sha256':port.expected_lock,'not_before_unix':start,'not_after_unix':end}
save('approval-used',approval)
ENV['PATH']='/home/gunger/.local/bin:'+ENV['PATH']
print('SINGLE_APPROVED_DRIVER_STARTED '+datetime.datetime.fromtimestamp(end,datetime.timezone.utc).isoformat(),flush=True)
p=subprocess.run([sys.executable,'packaging/r3-recovery/driver/main.py','--profile',str(profile_path),'--out',str(runout),'--run','--approval',str(O/'approval-used.json')],cwd=G,env=ENV,capture_output=True,timeout=1250)
(O/'driver.stdout').write_bytes(p.stdout);(O/'driver.stderr').write_bytes(p.stderr)
save('driver-exit',{'returncode':p.returncode,'run_directory':str(runout.relative_to(G)),'automatic_retry':False})
print('DRIVER_FINISHED '+str(p.returncode)+' '+p.stdout.decode()[-1800:],flush=True)
