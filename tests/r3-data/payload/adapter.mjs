// Offline generation/accounting only. Pure ESM; no native clients, IO or clock.
import {Random,payload,idFor} from '../core.mjs';

export const LIMITS=Object.freeze({minimum_value_bytes:1000,maximum_value_bytes:2097152,
 maximum_original_value_bytes:10000000,maximum_records:8,maximum_total_seconds:300});
const plans=new WeakMap();
const fail=()=>{throw Error('r3_payload_contract_rejected');};
const uint=x=>Number.isSafeInteger(x)&&x>=0;
const exact=(x,keys)=>x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).sort().join(',')===[...keys].sort().join(',');
const digest=(sha,value)=>{const result=sha(value);if(typeof result!=='string'||!(/^[a-f0-9]{64}$/).test(result))fail();return result;};
function canonical(x){
 if(x===null||typeof x!=='object')return JSON.stringify(x);
 if(Array.isArray(x))return '['+x.map(canonical).join(',')+']';
 return '{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}';
}
function freeze(x){if(x&&typeof x==='object'){Object.values(x).forEach(freeze);Object.freeze(x);}return x;}
function seedFor(seed,id){let h=2166136261;for(const c of `${seed}:${id}`)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;return h;}
function makeValue(plan,record){return payload(record.value_bytes,plan.content,new Random(seedFor(plan.seed,record.id)));}
function stateFor(plan){const state=plans.get(plan);if(!state)fail();return state;}
function recordFor(plan,id){const r=stateFor(plan).records.get(id);if(!r)fail();return r;}

/** Compile explicit finite sizes; returns metadata/checksums, never retained bodies.
 * sha256 is a trusted pure UTF-8 SHA256 callback (Node crypto in offline tests;
 * a later k6 callback/byte binding needs its own integration validation).
 */
export function compileProfile(input,sha256,cacheBodies=false){
 if(typeof cacheBodies!=='boolean')fail();
 if(typeof sha256!=='function'||!exact(input,['schema','run_id','seed','content','execution_enabled','deployment_enabled',
  'workloads_enabled','maximum_total_seconds','send_cutoff_seconds','maximum_original_value_bytes','records']))fail();
 if(input.schema!=='r3-payload-offline/v1'||!(/^r3-payload-[A-Za-z0-9_-]{1,40}$/).test(input.run_id)||
  !uint(input.seed)||input.seed>0xffffffff||!['seeded_ascii','repeated_ascii'].includes(input.content)||
  ['execution_enabled','deployment_enabled','workloads_enabled'].some(k=>input[k]!==false))fail();
 if(!uint(input.maximum_total_seconds)||input.maximum_total_seconds<1||input.maximum_total_seconds>LIMITS.maximum_total_seconds||
  !uint(input.send_cutoff_seconds)||input.send_cutoff_seconds<1||input.send_cutoff_seconds>=input.maximum_total_seconds||
  !uint(input.maximum_original_value_bytes)||input.maximum_original_value_bytes<1000||input.maximum_original_value_bytes>LIMITS.maximum_original_value_bytes||
  !Array.isArray(input.records)||input.records.length<1||input.records.length>LIMITS.maximum_records)fail();
 const topics=new Set(['kaas-sbx-a-events','kaas-sbx-a-audit','kaas-sbx-b-events','kaas-sbx-b-audit']);
 let bytes=0;
 const records=input.records.map((r,sequence)=>{
  if(!exact(r,['topic','purpose','value_bytes'])||!topics.has(r.topic)||!['boundary','control','probe'].includes(r.purpose)||
   !uint(r.value_bytes)||r.value_bytes<LIMITS.minimum_value_bytes||r.value_bytes>LIMITS.maximum_value_bytes)fail();
  bytes+=r.value_bytes;
  if(bytes>input.maximum_original_value_bytes)fail();
  return {id:idFor(input.run_id,r.topic,'r3-payload',sequence),sequence,topic:r.topic,purpose:r.purpose,value_bytes:r.value_bytes};
 });
 const plan={schema:'r3-payload-plan/v1',mode:'OFFLINE_ONLY',execution_enabled:false,deployment_enabled:false,workloads_enabled:false,
  run_id:input.run_id,seed:input.seed,content:input.content,generator:'preflight-core-ascii-xorshift32/fnv1a-record-seed-v1',
  maximum_total_seconds:input.maximum_total_seconds,send_cutoff_seconds:input.send_cutoff_seconds,
  maximum_original_value_bytes:input.maximum_original_value_bytes,planned_original_value_bytes:bytes,records};
 // Offline callers stream metadata only. The bounded runtime may retain at most
 // its <=10MB value budget privately to avoid generating every large body twice.
 const bodies=new Map();
 for(const record of records){const value=makeValue(plan,record);record.checksum=digest(sha256,value);if(cacheBodies)bodies.set(record.id,value);}
 plan.plan_sha256=digest(sha256,canonical(plan));
 freeze(plan);plans.set(plan,{records:new Map(records.map(r=>[r.id,r])),bodies});return plan;
}

/** Pure materialization for one expected original. This is never a Kafka send. */
export function generateRecord(plan,id,sha256){
 const record=recordFor(plan,id),value=stateFor(plan).bodies.get(id)??makeValue(plan,record);
 if(value.length!==record.value_bytes||digest(sha256,value)!==record.checksum)fail();
 return {...record,key:record.id,value};
}

/** Validate actual caller-supplied raw ASCII receipt bytes; producer ACK is separate. */
export function verifyReceipt(plan,id,message,sha256){
 const record=recordFor(plan,id);
 if(!exact(message,['topic','key','value','partition','offset'])||message.topic!==record.topic||message.key!==record.id||
  typeof message.value!=='string'||message.value.length!==record.value_bytes||!(/^[\x00-\x7f]*$/).test(message.value)||
  !uint(message.partition)||!uint(message.offset)||digest(sha256,message.value)!==record.checksum)fail();
 return Object.freeze({id:record.id,topic:record.topic,value_bytes:record.value_bytes,checksum:record.checksum,
  partition:message.partition,offset:message.offset});
}

/** One shared in-memory producer budget for all topics, not one budget per worker.
 * Calls declare synthetic observations only; there is no transport/retry/commit.
 */
export function createAccounting(plan,sha256){
 const binding=stateFor(plan);
 if(binding.accounting)return binding.accounting;
 const states=new Map(plan.records.map(record=>[record.id,{record,attempted:false,outcome:null,receipt:null,late_ack:false}]));
 let lastTime=0,attemptedBytes=0;
 function time(ms){if(!uint(ms)||ms<lastTime)fail();lastTime=ms;}
 function selected(id){const s=states.get(id);if(!s)fail();return s;}
 const accounting=Object.freeze({
  attempt(id,elapsed_ms){
   const s=selected(id);time(elapsed_ms);
   if(s.attempted||s.receipt||elapsed_ms>=plan.send_cutoff_seconds*1000||attemptedBytes+s.record.value_bytes>plan.maximum_original_value_bytes)fail();
   s.attempted=true;attemptedBytes+=s.record.value_bytes;return s.record;
  },
  outcome(id,outcome,elapsed_ms){
   const s=selected(id);time(elapsed_ms);
   if(!s.attempted||s.outcome||!['acknowledged','definitive_not_accepted','unresolved'].includes(outcome)||
    (outcome==='definitive_not_accepted'&&s.receipt))fail();
   s.outcome=outcome;s.late_ack=outcome==='acknowledged'&&elapsed_ms>=plan.send_cutoff_seconds*1000;
  },
  receipt(id,message,elapsed_ms){
   const s=selected(id);time(elapsed_ms);
   if(!s.attempted||s.receipt||s.outcome==='definitive_not_accepted')fail();
   s.receipt=verifyReceipt(plan,id,message,sha256);return s.receipt;
  },
  snapshot(elapsed_ms){
   time(elapsed_ms);
   const all=[...states.values()],sum=f=>all.filter(f).reduce((n,s)=>n+s.record.value_bytes,0);
   const acknowledged=sum(s=>s.outcome==='acknowledged'),rejected=sum(s=>s.outcome==='definitive_not_accepted');
   const unresolved=sum(s=>s.attempted&&(s.outcome===null||s.outcome==='unresolved'));
   const notAttempted=sum(s=>!s.attempted),received=sum(s=>s.receipt!==null);
   return freeze({schema:'r3-payload-accounting/v1',mode:'SYNTHETIC_OBSERVATIONS_ONLY',plan_sha256:plan.plan_sha256,
    planned_original_value_bytes:plan.planned_original_value_bytes,maximum_original_value_bytes:plan.maximum_original_value_bytes,
    attempted_original_value_bytes:attemptedBytes,acknowledged_original_value_bytes:acknowledged,
    definitive_not_accepted_original_value_bytes:rejected,unresolved_original_value_bytes:unresolved,not_attempted_original_value_bytes:notAttempted,
    late_acknowledged_original_value_bytes:sum(s=>s.late_ack),received_value_bytes:received,
    received_without_producer_ack_value_bytes:sum(s=>s.receipt&&s.outcome!=='acknowledged'),
    acknowledged_without_receipt_value_bytes:sum(s=>s.outcome==='acknowledged'&&!s.receipt),
    outcome_balance_matches:attemptedBytes===acknowledged+rejected+unresolved&&plan.planned_original_value_bytes===attemptedBytes+notAttempted,
    observed_elapsed_ms:lastTime,within_reported_total_time:lastTime<=plan.maximum_total_seconds*1000,
    records:all.map(s=>({id:s.record.id,topic:s.record.topic,value_bytes:s.record.value_bytes,checksum:s.record.checksum,
     outcome:s.attempted?(s.outcome??'unresolved'):'not_attempted',receipt:s.receipt,late_ack:s.late_ack})),
    offset_commit_validation:'NOT_IMPLEMENTED',durable_sink_validation:'NOT_IMPLEMENTED',runtime_acceptance:'NOT_ASSESSED'});
  },
 });
 binding.accounting=accounting;return accounting;
}
