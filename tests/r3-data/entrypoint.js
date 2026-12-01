// Deliberately non-armable candidate: no runtime.json, Job or active source root.
import native from 'k6/x/kaasr3data';
import crypto from 'k6/crypto';
import {compileProfile} from './payload/adapter.mjs';
import {runPayload} from './driver.mjs';
export const options={scenarios:{bounded:{executor:'shared-iterations',vus:1,iterations:1,maxDuration:'295s',gracefulStop:'0s'}}};
export default function(){throw new Error('r3_candidate_deployment_and_workloads_disabled');}
// Reviewed binding recipe for a later explicitly scoped runtime, never called here.
export function disabledBinding(profile,jobStartUnixMs){
 throw new Error('r3_candidate_not_armed');
 /*
 const sha=s=>crypto.sha256(s,'hex'),plan=compileProfile(profile,sha);
 // Require exact source/image/executable pins, live baseline and permission checks
 // BEFORE start. All four existing R2 Jobs remain suspended; use a new Job.
 if(!native.start(jobStartUnixMs).ok||!native.openEvidence(plan.run_id,plan.plan_sha256).ok)throw Error('start');
 const producer={},consumer={};
 for(const topic of [...new Set(plan.records.map(r=>r.topic))]){
  const owner=topic.startsWith('kaas-sbx-a-')?'kaas-sbx-a':'kaas-sbx-b';
  producer[topic]=native.openProducer(owner+'-producer',topic).handle;
  consumer[topic]=native.openConsumer(owner+'-consumer',topic,topic+'-group').handle;
  if(!native.position(consumer[topic]).ok)throw Error('position');
 }
 const result=runPayload(plan,{sha256:sha,now:()=>native.now(),persist:raw=>native.persistEvidence(raw),
  produce:(t,k,v)=>native.produce(producer[t],k,v),consume:t=>native.consume(consumer[t]),commit:t=>native.commit(consumer[t])});
 // Close every handle under remaining absolute deadline, seal journal, external
 // observer verifies actual final group offsets/quiescence and exact export bytes.
 // No return here constitutes a PASS. Caller must retain every uncertain outcome.
 */
}
