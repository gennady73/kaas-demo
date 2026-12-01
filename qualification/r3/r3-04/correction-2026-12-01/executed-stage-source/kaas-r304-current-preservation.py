assert jobs()==json.loads((O/'four-Jobs-before.json').read_text())
old=json.loads((O/'Kafka-current.json').read_text());k=get('kafka','kaas-kafka','kaas-dev');assert k['spec']==old['spec'];assert k['metadata']['generation']==old['metadata']['generation']
oldpods={r['metadata']['name']:r['metadata']['uid']for r in json.loads((O/'broker-placement.json').read_text())};current={p['metadata']['name']:p['metadata']['uid']for p in get('pods','kaas-kafka')['items']if p['metadata']['name']in oldpods};assert current==oldpods
users=get('kafkausers','kaas-kafka')['items'];oldusers=json.loads((G/'qualification/r3/r3-04/runtime-preparation-2026-12-01/tenant-kafkausers.json').read_text())
for before in oldusers:
 name=before['metadata']['name'];current=next(u for u in users if u['metadata']['name']==name);expected=json.loads(json.dumps(before['spec']))
 if name.endswith('-consumer'):expected['quotas']['consumerByteRate']=262144
 assert current['spec']==expected and current['metadata']['uid']==before['metadata']['uid']
save('quota-preservation',{'original_four_Jobs_unchanged_suspended':True,'Kafka_spec_and_generation_unchanged':True,'broker_Pod_UIDs_unchanged_no_rollout':True,'only_two_consumer_quota_fields_changed':True,'other_user_specs_and_UIDs_unchanged':True,'deletion_enabled':False,'external_notifications_enabled':False});print('QUOTA_CHANGE_PRESERVATION_VERIFIED',flush=True)
