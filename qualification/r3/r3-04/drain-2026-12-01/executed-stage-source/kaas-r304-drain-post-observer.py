assert json.loads((D/'runtime-result.json').read_text())['status']=='ORIGINAL_FOUR_RECONCILED_REQUIRES_EXTERNAL_AUDIT'
# Existing pinned immutable metadata source; one observation, no values/consumer assignment.
old=G/'qualification/r3/r3-04/bounded-run-2026-12-01';docs=list(yaml.safe_load_all((old/'metadata-before.yaml').read_text()));existing=get('configmap','kaas-demo',docs[0]['metadata']['name']);assert existing['data']==docs[0]['data']
job=docs[1];job['metadata']['name']='kaas-r304-drain-offset-after-20261201';raw=yaml.safe_dump(job,sort_keys=False).encode();(D/'metadata-after.yaml').write_bytes(raw);create_objects(raw,'drain-post-observer-create');DRAIN_OBSERVER_JOB=job['metadata']['name'];print('DRAIN_POST_METADATA_SUBMITTED',flush=True)
