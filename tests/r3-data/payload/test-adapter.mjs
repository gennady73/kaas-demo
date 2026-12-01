// New-code memory-only checks; no k6, Kafka clients, network, files written or timers.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {compileProfile,generateRecord,verifyReceipt,createAccounting,LIMITS} from './adapter.mjs';
const sha=x=>createHash('sha256').update(x,'utf8').digest('hex');
const sample=JSON.parse(fs.readFileSync(new URL('./sample.disabled.json',import.meta.url)));
const clone=x=>structuredClone(x);
const small=()=>({...clone(sample),records:clone(sample.records.slice(0,4))});
const wire=record=>({topic:record.topic,key:record.id,value:record.value,partition:0,offset:0});

test('exact byte size and checksum over interior values and both endpoints',()=>{
 const input=small();input.records=[1000,1001,65536,1048576,2097152].map(value_bytes=>({topic:'kaas-sbx-a-events',purpose:'probe',value_bytes}));
 const plan=compileProfile(input,sha);
 for(const expected of plan.records){
  const r=generateRecord(plan,expected.id,sha);
  assert.equal(Buffer.byteLength(r.value,'utf8'),expected.value_bytes);assert.equal(r.value.length,expected.value_bytes);
  assert.equal(sha(r.value),expected.checksum);assert.equal(r.key,expected.id);assert.equal('value' in expected,false);
  assert.equal(verifyReceipt(plan,r.id,wire(r),sha).value_bytes,expected.value_bytes);
 }
 assert.equal(LIMITS.maximum_value_bytes,2097152);
});

test('same inputs reproduce identities, values, checksums and plan hash; seed changes content',()=>{
 const a=compileProfile(small(),sha),b=compileProfile(small(),sha),changed=small();changed.seed++;
 const c=compileProfile(changed,sha);
 assert.deepEqual(a,b);assert.equal(new Set(a.records.map(r=>r.id)).size,4);
 const r=a.records[0];assert.equal(generateRecord(a,r.id,sha).value,generateRecord(b,r.id,sha).value);
 assert.notEqual(a.records[0].checksum,c.records[0].checksum);assert.notEqual(a.plan_sha256,c.plan_sha256);
 assert.ok(Object.isFrozen(a)&&Object.isFrozen(a.records)&&Object.isFrozen(a.records[0]));
});

test('four boundary values plus controls use one exact cross-topic producer budget',()=>{
 const plan=compileProfile(sample,sha),ledger=createAccounting(plan,sha);
 assert.equal(createAccounting(plan,sha),ledger,'same compiled plan cannot acquire a second independent budget');
 assert.equal(plan.planned_original_value_bytes,4*2097152+4*1000);assert.equal(plan.planned_original_value_bytes,8392608);
 assert.equal(plan.records.filter(r=>r.value_bytes===2097152).length,4);
 let time=0;for(const r of plan.records){ledger.attempt(r.id,++time);ledger.outcome(r.id,'acknowledged',++time);}
 const s=ledger.snapshot(++time);
 assert.equal(s.attempted_original_value_bytes,8392608);assert.equal(s.acknowledged_original_value_bytes,8392608);
 assert.equal(s.acknowledged_without_receipt_value_bytes,8392608);assert.equal(s.received_value_bytes,0);
 assert.equal(s.outcome_balance_matches,true);assert.equal(s.runtime_acceptance,'NOT_ASSESSED');
 const short=clone(sample);short.maximum_original_value_bytes=8392607;assert.throws(()=>compileProfile(short,sha));
 assert.throws(()=>ledger.attempt(plan.records[0].id,++time));assert.throws(()=>ledger.attempt('unplanned/extra',++time));
});

test('outcome sets conserve originals; receipts do not manufacture ACKs or commits',()=>{
 const plan=compileProfile(small(),sha),ledger=createAccounting(plan,sha),[a,b,c,d]=plan.records;
 ledger.attempt(a.id,1);ledger.outcome(a.id,'acknowledged',2);
 ledger.receipt(a.id,wire(generateRecord(plan,a.id,sha)),3);
 ledger.attempt(b.id,4);ledger.outcome(b.id,'definitive_not_accepted',5);
 ledger.attempt(c.id,6);ledger.outcome(c.id,'unresolved',7);
 ledger.receipt(c.id,wire(generateRecord(plan,c.id,sha)),8);
 const s=ledger.snapshot(9);
 assert.equal(s.attempted_original_value_bytes,3000);assert.equal(s.acknowledged_original_value_bytes,1000);
 assert.equal(s.definitive_not_accepted_original_value_bytes,1000);assert.equal(s.unresolved_original_value_bytes,1000);
 assert.equal(s.not_attempted_original_value_bytes,1000);assert.equal(s.received_value_bytes,2000);
 assert.equal(s.received_without_producer_ack_value_bytes,1000);assert.equal(s.outcome_balance_matches,true);
 assert.equal(s.records.find(r=>r.id===d.id).outcome,'not_attempted');assert.equal(s.offset_commit_validation,'NOT_IMPLEMENTED');
 assert.throws(()=>ledger.receipt(b.id,wire(generateRecord(plan,b.id,sha)),10));
 assert.throws(()=>ledger.receipt(a.id,wire(generateRecord(plan,a.id,sha)),10));
 assert.throws(()=>ledger.outcome(c.id,'acknowledged',10));
});

test('unreturned attempt remains unresolved; cutoff stops new work and late settlement remains visible',()=>{
 const plan=compileProfile(small(),sha),ledger=createAccounting(plan,sha),[a,b]=plan.records;
 ledger.attempt(a.id,239999);
 assert.equal(ledger.snapshot(239999).unresolved_original_value_bytes,1000);
 assert.throws(()=>ledger.attempt(b.id,240000));
 ledger.outcome(a.id,'acknowledged',300001);
 ledger.receipt(a.id,wire(generateRecord(plan,a.id,sha)),300002);
 const s=ledger.snapshot(300003);assert.equal(s.late_acknowledged_original_value_bytes,1000);
 assert.equal(s.within_reported_total_time,false);assert.equal(s.received_value_bytes,1000);
 assert.throws(()=>ledger.snapshot(2));assert.equal(s.not_attempted_original_value_bytes,3000);
});

test('receipt bytes, topic, ID and safe location must actually match; multibyte substitution rejects',()=>{
 const plan=compileProfile(small(),sha),r=generateRecord(plan,plan.records[0].id,sha),valid=wire(r);
 assert.equal(verifyReceipt(plan,r.id,valid,sha).checksum,r.checksum);
 for(const change of [{topic:'kaas-sbx-b-events'},{key:'foreign'},{value:'x'.repeat(1000)},
  {value:'é'+r.value.slice(1)},{partition:-1},{offset:-1001},{offset:true},{offset:1.5},{offset:Number.MAX_SAFE_INTEGER+1}]){
  assert.throws(()=>verifyReceipt(plan,r.id,{...valid,...change},sha));
 }
});

test('disabled compiler rejects unsupported sizes, armed/unknown inputs and oversized profiles',()=>{
 for(const bad of [999,2097153,1000.5,true,0,-1]){
  const x=small();x.records[0].value_bytes=bad;assert.throws(()=>compileProfile(x,sha));
 }
 for(const key of ['execution_enabled','deployment_enabled','workloads_enabled']){
  const x=small();x[key]=true;assert.throws(()=>compileProfile(x,sha));
 }
 for(const change of [{endpoint:'https://unexpected'},{maximum_total_seconds:301},{send_cutoff_seconds:300},
  {maximum_original_value_bytes:10000001},{seed:-1},{seed:4294967296},{content:'utf8_random'}]){
  assert.throws(()=>compileProfile({...small(),...change},sha));
 }
 const tooMany=small();tooMany.records=Array(9).fill(tooMany.records[0]);assert.throws(()=>compileProfile(tooMany,sha));
 const tooLarge=small();tooLarge.records=Array(5).fill({...tooLarge.records[0],value_bytes:2097152});assert.throws(()=>compileProfile(tooLarge,sha));
 const wrongTopic=small();wrongTopic.records[0].topic='kaas-dev-smoke-01';assert.throws(()=>compileProfile(wrongTopic,sha));
 assert.throws(()=>compileProfile(small(),()=>''));
});

test('plans require explicit compilation and cannot be rehashed or cloned into accounting authority',()=>{
 const plan=compileProfile(small(),sha);
 assert.throws(()=>createAccounting(clone(plan),sha));assert.throws(()=>generateRecord(clone(plan),plan.records[0].id,sha));
 assert.throws(()=>{plan.records[0].value_bytes=2097152;});
 const repeated=small();repeated.content='repeated_ascii';const p=compileProfile(repeated,sha);
 assert.equal(generateRecord(p,p.records[0].id,sha).value,'x'.repeat(1000));
});

test('optional private runtime cache preserves metadata/hash and byte output',()=>{
 const p=small();const a=compileProfile(p,sha),b=compileProfile(p,sha,true);
 assert.equal(a.plan_sha256,b.plan_sha256);
 for(let i=0;i<a.records.length;i++)assert.equal(generateRecord(a,a.records[i].id,sha).value,generateRecord(b,b.records[i].id,sha).value);
 assert.throws(()=>compileProfile(p,sha,'true'));
});
