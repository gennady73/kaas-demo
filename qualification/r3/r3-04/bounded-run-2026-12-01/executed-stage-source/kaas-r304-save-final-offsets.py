# Preserve the actual lagging final offsets; do not turn an incomplete run into a pass.
assert len(final)==4
for r in final.values():assert r['members']==0 and type(r['log_start'])is int and type(r['log_end'])is int and type(r['committed'])is int and r['log_start']<=r['committed']<=r['log_end']
(E/'final-offsets.json').write_text(json.dumps(final,indent=2)+'\n');(E/'metadata-after-lifecycle.json').write_text(json.dumps({'job':meta(j),'status':j['status'],'Pod':{'metadata':meta(ps[0]),'status':ps[0]['status']}},indent=2)+'\n');print('FINAL_ACTUAL_OFFSETS',final,flush=True)
