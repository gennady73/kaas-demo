assert jobs()==before_jobs
# Re-evaluate the complete published guarded patch immediately before mutation.
patch=json.loads((P/'forward/application-source.patch.json.disabled').read_text());current=get(APP)
assert current['metadata']['uid']==patch[0]['value'] and current['spec']==patch[1]['value'];assert not current.get('operation')
save('forward-source-patch-request',patch)
changed=json.loads(req(APP,'PATCH',patch));save('application-after-repin',changed)
assert changed['spec']==yaml.safe_load((P/'forward/application.yaml.disabled').read_text())['spec'];print('PINNED_SOURCE_APPLIED_NO_SYNC',flush=True)
