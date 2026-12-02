from pathlib import Path
import json,yaml,hashlib,subprocess,shutil
G=Path('/home/gunger/Projects/kaas-solution/kaas-demo');E=G/'qualification/r3/r3-05/followup-2026-12-02';P=G/'packaging/r3-quota';read=lambda p:json.loads(p.read_text());sha=lambda x:hashlib.sha256(x).hexdigest()
offsets=read(E/'offsets-before.json');topology=read(E/'topology-before.json');pair=[next(t for t in topology if t['topic']==name)for name in ['kaas-sbx-a-events','kaas-sbx-b-events']];assert pair[0]['leader']==pair[1]['leader'] and all(len(t['ISR'])==2 for t in pair)
plan=read(P/'plan.disabled.json');plan.update(run_id='r3-payload-q05-20261202q1',broker=pair[0]['leader'],baseline_A=offsets[plan['topic_A']]['committed'],baseline_B=offsets[plan['topic_B']]['committed'],attribution_limit='Capture separate typed user-only Produce/Fetch/Request gauges on the selected shared broker. Inactive sensors are absent, not zero; stop on health/instrumentation gap after bounded baseline initialization within this one run.')
for t in pair:assert offsets[t['topic']]['committed']==offsets[t['topic']]['log_end'] and offsets[t['topic']]['members']==0
plan['typed_measurement_contract']={'instrumentation':'Previously activated14rules, installed exporter1.5.0.redhat-00001','collection_interval_seconds':10,'per_scrape_timeout_seconds':12,'initialization':'Existing B baseline begins45s; A producer begins65s and A consumer145s. No additional warmup records or schedule changes. First active phase traffic initializes its sensors.','require_active_user_samples_by_ms':{'kaas-sbx-b-producer':80000,'kaas-sbx-b-consumer':80000,'kaas-sbx-a-producer':90000,'kaas-sbx-a-consumer':175000},'required_for_each_active_principal':['respective Produce or Fetch byte-rate and throttle-time','Request request-time and throttle-time'],'stop_on':'Health failure, exporter errors, wrong entity/nonfinite/negative metrics or required active user metrics not observed by the bounded initialization deadline. Suspend only this new Job, no retries.','criteria':'Delivery/offset reconciliation and unchanged existing B p95 criterion; independently report positive byte and Request throttle evidence per exact user and selected broker. Mixed positive values mean mixed binding, not byte-only attribution. No positive byte throttle is inconclusive, not PASS.','no_extra_traffic_or_budget':True}
raw=(json.dumps(plan,indent=2)+'\n').encode();(E/'plan.json').write_bytes(raw)
docs=list(yaml.safe_load_all((P/'client.disabled.yaml').read_text()));cm,arm,job=docs
original=cm['data']['core.mjs'];needle='p.baseline_A===p.baseline_B&&Number.isSafeInteger(p.baseline_A)&&p.baseline_A>=0';replacement='Number.isSafeInteger(p.baseline_A)&&p.baseline_A>=0&&Number.isSafeInteger(p.baseline_B)&&p.baseline_B>=0';assert original.count(needle)==1;cm['data']['core.mjs']=original.replace(needle,replacement)
# All sending/consuming/deadline/finite schedule logic remains unchanged.
assert cm['data']['core.mjs'].replace(replacement,needle)==original
sources=read(P/'sources.json');assert all(sha(cm['data'][n].encode())==h for n,h in sources['files'].items() if n!='core.mjs');sources['files']['core.mjs']=sha(cm['data']['core.mjs'].encode());cm['data']['sources.json']=json.dumps(sources,indent=2)+'\n';cm['data']['plan.json']=raw.decode()
runtime=read(P/'runtime.disabled.json');runtime.update(plan_sha256=sha(raw),sources_sha256=sha(cm['data']['sources.json'].encode()));cm['data']['runtime.json']=json.dumps(runtime,indent=2)+'\n'
cm['metadata']['name']='kaas-r305-run-20261202q1';arm['metadata']['name']='kaas-r305-arm-20261202q1';job['metadata']['name']='kaas-r305-quota-20261202q1'
for v in job['spec']['template']['spec']['volumes']:
 if v['name']=='arming':v['configMap']['name']=arm['metadata']['name']
 if v['name']=='quota':v['configMap']['name']=cm['metadata']['name']
(E/'prepared.disabled.yaml').write_text(yaml.safe_dump_all([cm,arm,job],sort_keys=False))
S=E/'executed-source';S.mkdir(exist_ok=True)
for n in sources['files']:(S/n).write_text(cm['data'][n])
(S/'sources.json').write_text(cm['data']['sources.json']);(E/'runtime.disabled.json').write_text(json.dumps(runtime,indent=2)+'\n')
(S/'test-core.mjs').write_bytes((G/'tests/r3-quota/test-core.mjs').read_bytes())
(S/'test-independent-offsets.mjs').write_text('''import assert from 'node:assert/strict';import {checkPlan}from './core.mjs';import fs from 'node:fs';
const p=JSON.parse(fs.readFileSync(new URL('../plan.json',import.meta.url)));assert.equal(checkPlan(p),true);assert.notEqual(p.baseline_A,p.baseline_B);
for(const field of ['baseline_A','baseline_B'])for(const value of [true,-1,1.5,Number.MAX_SAFE_INTEGER+1])assert.throws(()=>checkPlan({...p,[field]:value}));
console.log('PASS independent nonnegative safe-integer offsets; 8 invalid cases rejected; no equality/reset assumption');
''')
for script in ['test-core.mjs','test-independent-offsets.mjs']:
 p=subprocess.run(['node',str(S/script)],capture_output=True,text=True,cwd=G);(E/(script+'.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
(E/'preflight-source-review.json').write_text(json.dumps({'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=G,text=True).strip(),'change':'Independent valid tenant offset baselines; all runtime schedule/traffic/quotas/deadlines unchanged','previous_invalid_assumption':'Different tenant topics must have equal absolute committed offsets','current_offsets':offsets,'plan_sha256':sha(raw),'sources':sources,'image':runtime['image_reference'],'original_sources_unchanged':True,'offline_checks':'Original16 core scenarios plus unequal-offset positive and8 invalid baseline cases PASS','run_attempts_authorized':1},indent=2)+'\n')
print('PREPARED_ONE_ATTEMPT_3993000_BYTES_300S',plan['baseline_A'],plan['baseline_B'])
