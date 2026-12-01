import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import {compileProfile} from './payload/adapter.mjs';
import {executePayload} from './session.mjs';
const sha=s=>createHash('sha256').update(s).digest('hex');
function fixture(){
 const profile=JSON.parse(fs.readFileSync(new URL('./payload/sample.disabled.json',import.meta.url)));profile.run_id='r3-payload-local-session';
 const plan=compileProfile(profile,sha),source='b'.repeat(64),binary='a'.repeat(64);let ms=1000,id=0,produce=0,commit=0,start=0,close=0,identity=0;const topicFor={},queues={},next={},events=[];
 const runtime={schema:'r3-payload-runtime/v1',mode:'ONE_BOUNDED_PAYLOAD_RUN',execution_authorized:true,deployment_authorized:true,authority_reference:'synthetic/offline-only',profile,expected_plan_sha256:plan.plan_sha256,expected_source_manifest_sha256:source,expected_binary_sha256:binary,image_reference:'image-registry.openshift-image-registry.svc:5000/kaas-demo/fixture@sha256:'+'c'.repeat(64),job_start_unix_ms:1000,maximum_total_seconds:300,deletion_enabled:false,external_notifications_enabled:false,application_retries:0,required_acks:'all'};
 const native={identity:()=>{identity++;return {ok:true,binary_sha256:binary,mapping_id:'KAAS_R3_DATA_CONFLUENT_2_14_V2',native_version:'2.14.0'};},start:()=>{start++;return {ok:true};},now:()=>ms++,openEvidence:()=>({ok:true}),snapshot:()=>({ok:true,members:0,membership_observed:true,log_start_offset:41,log_end_offset:41,committed_offset:41}),openProducer:(owner,t)=>{topicFor[++id]=t;return {ok:true,handle:id};},openConsumer:(owner,t,g)=>{topicFor[++id]=t;return {ok:true,handle:id};},positions:ids=>({ok:true,complete:true,positions:ids.map(handle=>({ok:true,handle,position:41}))}),persistEvidence:raw=>{events.push(JSON.parse(raw));return {ok:true,durable:true,event_sha256:sha(raw)};},
 produceBatch:(handles,keys,values)=>{produce++;return {ok:true,complete:true,outcomes:handles.map((h,i)=>{const topic=topicFor[h],offset=next[topic]??41;next[topic]=offset+1;(queues[topic]??=[]).push({topic,key:keys[i],value:values[i],partition:0,offset});return {ok:true,id:keys[i],index:i,topic,partition:0,offset,value_bytes:values[i].length};})};},
 consumeAny:()=>{const topic=Object.keys(queues).find(t=>queues[t].length);return {ok:true,messages:topic?[queues[topic].shift()]:[]};},commit:()=>{commit++;return {ok:true};},closeAll:()=>{close++;return {ok:true,complete:true};},closeEvidence:()=>({ok:true,events:events.length,bytes:1,sha256:'d'.repeat(64)}),finishRun:raw=>({ok:true,durable:true,bytes:raw.length,sha256:sha(raw)})};
 return {runtime,events,native,deps:{native,sha256:sha,sourceDigest:source,wall:()=>2000},counts:()=>({produce,commit,start,close,identity}),setTime:n=>{ms=n;}};
}
{
 const f=fixture();const r=executePayload(f.runtime,f.deps);assert.equal(r.status,'RUNTIME_COMPLETE_REQUIRES_EXTERNAL_AUDIT');assert.equal(f.events.length,32);assert.equal(f.counts().commit,8);assert.equal(r.live_acceptance,'NOT_ASSESSED');console.log('PASS complete finite8records and cleanup/seal');
}
{
 const f=fixture();f.runtime.execution_authorized=false;const r=executePayload(f.runtime,f.deps);assert.equal(r.status,'INCOMPLETE_STOPPED_NO_RETRY');assert.deepEqual(f.counts(),{produce:0,commit:0,start:0,close:0,identity:0});console.log('PASS disabled before native identity/credentials/clients');
}
{
 const f=fixture();f.runtime.expected_source_manifest_sha256='e'.repeat(64);executePayload(f.runtime,f.deps);assert.equal(f.counts().start,0);console.log('PASS pin mismatch before credential validation');
}
{
 const f=fixture();f.native.snapshot=()=>({ok:true,members:1,membership_observed:true,log_start_offset:41,log_end_offset:41,committed_offset:41});executePayload(f.runtime,f.deps);assert.equal(f.counts().produce,0);assert.equal(f.counts().close,1);console.log('PASS active group blocks sends and closes startup');
}
{
 const f=fixture();f.native.positions=ids=>({ok:true,complete:true,positions:ids.map(handle=>({ok:true,handle,position:42}))});executePayload(f.runtime,f.deps);assert.equal(f.counts().produce,0);console.log('PASS offset drift blocks sends');
}
{
 const f=fixture();f.native.persistEvidence=()=>({ok:false});executePayload(f.runtime,f.deps);assert.equal(f.counts().produce,0);console.log('PASS lost evidence ACK blocks batch');
}
{
 const f=fixture(),original=f.native.consumeAny;f.native.consumeAny=()=>{const r=original();if(r.messages.length)r.messages[0].value='corrupt';return r;};executePayload(f.runtime,f.deps);assert.equal(f.counts().commit,0);console.log('PASS actual raw receipt mismatch blocks commit');
}
{
 const f=fixture();f.native.finishRun=()=>({ok:false});const r=executePayload(f.runtime,f.deps);assert.equal(r.status,'INCOMPLETE_STOPPED_NO_RETRY');assert.equal(r.completion_persisted,false);console.log('PASS completion persistence required');
}
{
 const f=fixture();f.native.closeAll=()=>({ok:true,complete:false});const r=executePayload(f.runtime,f.deps);assert.equal(r.status,'INCOMPLETE_STOPPED_NO_RETRY');console.log('PASS cleanup failure cannot complete');
}
{
 const f=fixture(),original=f.native.produceBatch;f.native.produceBatch=(...a)=>{const r=original(...a);r.outcomes[1]={ok:false,id:r.outcomes[1].id};r.complete=false;return r;};const r=executePayload(f.runtime,f.deps);assert.equal(f.counts().produce,1);assert.equal(f.counts().commit,0);assert.equal(r.driver.acknowledged,7);console.log('PASS partial ACK settlement and no retry');
}
