# Raw log exists only in bounded process memory; save classifications, not messages/hashes.
import re
p=oc(['logs','deployment/rhbk-operator','-n','keycloak','--since=6h','--tail=300','--timestamps','--limit-bytes=65536'],check=False)
assert p.returncode==0,'operator_log_read_failed'
raw=p.stdout.decode(errors='replace');lines=raw.splitlines();classified=[]
for line in lines:
 relevant=any(word in line for word in ['kaas-c5-poc-import','KeycloakRealmImport','172.30.0.1:443','/statefulsets/keycloak','rhbk-operator'])
 if not relevant:continue
 timestamp=re.match(r'^(\d{4}-\d\d-\d\dT[0-9:.]+Z)',line)
 classified.append({'timestamp':timestamp.group(1)if timestamp else None,'names_kaas_import':'kaas-c5-poc-import'in line,'names_KeycloakRealmImport':'KeycloakRealmImport'in line,'names_Keycloak_StatefulSet_path':'/statefulsets/keycloak'in line,'mentions_timeout':bool(re.search(r'timeout|timed out|timeout period',line,re.I)),'mentions_10000ms':'10000ms'in line,'mentions_completed_or_success':bool(re.search(r'complete|success',line,re.I)),'mentions_error_or_exception':bool(re.search(r'error|exception',line,re.I)),'raw_message_not_saved':True})
save('bounded-operator-log-summary',{'status':'READ_ONLY_BOUNDED_LOG_CLASSIFICATION_ONLY','read_at_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'existing keycloak/rhbk-operator Deployment log API','since':'6h','tail_max':300,'byte_limit':65536,'returned_bytes':len(p.stdout),'returned_lines':len(lines),'selected_classifications':classified,'raw_messages_and_hashes_not_saved':True,'sensitive_values_retained':False,'no_matching_line_does_not_prove_no_error':True,'successful_keyword_does_not_prove_CR_status_repair':True,'no_reconciliation_trigger_or_workload':True})
raw='';p=None
assert jobs()==json.loads((O/'protected-jobs-before.json').read_text());save('protected-jobs-after',jobs())
save('closeout',{'status':'ONE_BOUNDED_OPERATOR_LOG_READ_COMPLETE','log_reads':1,'raw_log_saved':False,'all21Jobs_unchanged_suspended':True,'workloads_or_resource_mutations':0,'Secret_API_calls':0,'Kafka_topic_data':0,'reimport_or_reconcile_triggered':False,'no_further_polling':True})
print('One bounded operator log summarized:',len(lines),'lines,',len(classified),'relevant classifications; no raw messages persisted or state changed',flush=True)
