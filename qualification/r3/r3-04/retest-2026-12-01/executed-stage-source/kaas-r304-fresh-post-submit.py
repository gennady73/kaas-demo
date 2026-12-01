assert json.loads((F/'runtime-result.json').read_text())['status']=='RUNTIME_COMPLETE_REQUIRES_EXTERNAL_AUDIT'
j=get('job','kaas-demo',FRESH_JOB);assert j['status'].get('succeeded')==1
old=G/'qualification/r3/r3-04/bounded-run-2026-12-01';docs=list(yaml.safe_load_all((old/'metadata-before.yaml').read_text()));existing=get('configmap','kaas-demo',docs[0]['metadata']['name']);assert existing['data']==docs[0]['data'];job=docs[1];job['metadata']['name']='kaas-r304-fresh-offset-after-20261201'
raw=yaml.safe_dump(job,sort_keys=False).encode();(F/'metadata-after.yaml').write_bytes(raw);create_objects(raw,'fresh-post-observer-create');FRESH_OBSERVER_JOB=job['metadata']['name'];print('FRESH_POST_METADATA_SUBMITTED',flush=True)
