# Recover evidence of the already-started single control; never unsuspend or create another Pod.
ROLE='positive_before';NAME=registrations[ROLE]['name']
j=get('job','kaas-demo',NAME);save('recovery-Job-positive_before',j)
ps=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+NAME,'-o','json']).stdout)['items'];save('recovery-Pods-positive_before',ps)
for p in ps:
 logs=oc(['logs','-n','kaas-demo',p['metadata']['name'],'-c','tcp-observation','--limit-bytes=16384'],check=False);(O/'recovered-stdout-positive_before.txt').write_bytes(logs.stdout)
 save('recovery-log-status',{'exit_code':logs.returncode,'stderr':logs.stderr.decode()[:200]})
save('collector-runtime-finding',{'id':'NET-H-COLLECTOR-02','status':'INCONCLUSIVE_PENDING_RECONCILIATION','observed':'API omits default-false hostNetwork; collector indexed missing key after first Job start','correction':'Use documented API false default via .get(hostNetwork,False) in metadata validation','original_phase_starts':started_roles,'probe_retried':False,'stop_patch_attempted':True,'default_false_evidence':'Prepared manifest hostNetwork:false; API response omitted field','source_observer_changed':False})
print('Already-started control recovered; no new start or retry',flush=True)
