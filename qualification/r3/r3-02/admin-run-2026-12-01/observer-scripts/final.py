# Read-only closeout: preserve source spec, both credential bindings and original nine Jobs.
assert json.loads((O/'conclusion.json').read_text())['new_Job_suspended'] is True
for name,expected_file in [('kaas-sbx-a-producer','tenant-user.json'),(USER,'observer-user.json')]:
 actual=get('kafkauser','kaas-kafka',name);assert actual['spec']==json.loads((O/expected_file).read_text())['spec']
 if name==USER:save('observer-user-final',actual)
appnow=get('application','openshift-gitops',APP);assert appnow['spec']==app['spec'] and not appnow.get('operation');assert appnow['status']['sync']['status']=='Synced' and appnow['status']['sync']['revision']==RESOURCE_PIN
save('observer-application-final',appnow)
s=get('secret','kaas-kafka',USER);t=get('secret','kaas-demo',USER)
a=bytearray(base64.b64decode(s['data']['password'],validate=True));b=bytearray(base64.b64decode(t['data']['password'],validate=True));assert hmac.compare_digest(a,b)
save('observer-credential-final',{'source_UID':s['metadata']['uid'],'source_resourceVersion':s['metadata']['resourceVersion'],'destination_UID':t['metadata']['uid'],'destination_resourceVersion':t['metadata']['resourceVersion'],'passwords_match_in_memory':True,'credential_values_or_hashes_exported':False})
a[:]=b'\0'*len(a);b[:]=b'\0'*len(b);s.clear();t.clear();del a,b,s,t
JOBS.append(NAME);final=jobs();assert final[:9]==json.loads((O/'protected-jobs-before.json').read_text());save('all-ten-Jobs-final',final)
save('session-closeout',{'status':'PASS_PRESERVATION','all_ten_Jobs_suspended_active0':True,'original_nine_UID_RV_unchanged':True,'original_four_client_Job_mutations':0,'new_probe_Job_suspended':True,'tenant_ACL_changes':False,'observer_exact_read_only_spec_retained':True,'observer_Application_manual_Synced':True,'observer_credential_binding_unchanged':True,'deletion_policy_changes':0,'Registry_API_operations':0,'external_notifications':0,'Kafka_topic_value_bytes':0,'case_attempts':1,'case_retries':0,'further_cases_enabled':False})
print('Final ten-Job check passed; observer remains read-only/manual; no further case started',flush=True)
