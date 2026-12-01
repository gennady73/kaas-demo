name='kaas-r304-payload-20261201-1646';ps=json.loads(oc(['get','pods','-n','kaas-demo','-l','job-name='+name,'-o','json']).stdout)['items'];assert len(ps)==1 and ps[0]['status']['phase']in ['Succeeded','Failed'],'WAIT_FOR_CLIENT_TERMINATION'
# Independent post-run metadata observation; no subscriptions or topic data.
docs=list(yaml.safe_load_all((E/'metadata-before.yaml').read_text()));job=docs[1];job['metadata']['name']='kaas-r304-offset-after-20261201'
assert not oc(['get','job',job['metadata']['name'],'-n','kaas-demo','--ignore-not-found','-o','name']).stdout.strip()
raw=yaml.safe_dump(job,sort_keys=False).encode();(E/'metadata-after.yaml').write_bytes(raw);created=buildcmd(['create','-f','-','-o','name'],raw);(E/'metadata-after-created.json').write_text(json.dumps({'objects':created.decode().splitlines(),'scope':'metadata only'},indent=2)+'\n');print('METADATA_AFTER_SUBMITTED',flush=True)
