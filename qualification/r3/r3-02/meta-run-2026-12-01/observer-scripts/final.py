assert json.loads((O/'conclusion.json').read_text())['status']=='PASS_SCOPED_META'
JOBS.append(NAME)
final=jobs();assert len(final)==9;save('all-nine-Jobs-final',final)
for expected in json.loads((O/'protected-jobs-before.json').read_text()):assert next(x for x in final if x['name']==expected['name'])==expected
save('session-closeout',{'status':'PASS','nine_Jobs_suspended_active0':True,'original_eight_UID_RV_unchanged':True,'client_Job_mutations':0,'new_probe_Job_suspended':True,'deletion_policy_changes':0,'Registry_API_operations':0,'external_notifications':0,'Kafka_topic_value_bytes':0,'case_attempts':1,'case_retries':0,'further_cases_enabled':False})
print('Final9Job check passed; no further case authorized/started',flush=True)
