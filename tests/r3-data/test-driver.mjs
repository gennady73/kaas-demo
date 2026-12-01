import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import {compileProfile} from './payload/adapter.mjs';
import {runPayload} from './driver.mjs';
const sha=s=>createHash('sha256').update(s).digest('hex');
function fixture(){
 const profile=JSON.parse(fs.readFileSync(new URL('./payload/sample.disabled.json',import.meta.url)));
 const plan=compileProfile(profile,sha),queues={},events=[];let clock=0,produced=0,committed=0;
 const deps={sha256:sha,now:()=>clock++,persist:raw=>{events.push(JSON.parse(raw));return {ok:true,durable:true,event_sha256:sha(raw)};},
  produce:(topic,key,value)=>{const q=queues[topic]??=[];const offset=q.length+41;q.push({topic,key,value,partition:0,offset});produced++;return {ok:true,topic,partition:0,offset};},
  consume:topic=>({ok:true,messages:[queues[topic].shift()]}),commit:()=>{committed++;return {ok:true};}};
 // Offset allocation is independent of queue drain; all produces precede receipts.
 return {plan,deps,events,counts:()=>({produced,committed}),setClock:v=>{clock=v;}};
}
{
 const f=fixture(),r=runPayload(f.plan,f.deps);assert.equal(r.received,8);assert.equal(f.events.length,32);assert.equal(f.counts().committed,8);
 assert.equal(f.events.filter(e=>e.type==='receipt').reduce((n,e)=>n+e.value_bytes,0),8392608);
 console.log('PASS: eight records including four2MiB values, durable receipt before each commit');
}
{
 const f=fixture();f.deps.persist=()=>({ok:true,durable:false});runPayload(f.plan,f.deps);assert.equal(f.counts().produced,0);console.log('PASS: evidence failure prevents sends');
}
{
 const f=fixture(),old=f.deps.consume;f.deps.consume=t=>{const r=old(t);r.messages[0].value='bad';return r;};runPayload(f.plan,f.deps);assert.equal(f.counts().committed,0);console.log('PASS: corrupt receipt prevents commit');
}
{
 const f=fixture();f.deps.produce=()=>({ok:false,category:'timeout'});const r=runPayload(f.plan,f.deps);assert.equal(r.attempted,1);assert.equal(r.acknowledged,0);console.log('PASS: ambiguous send stops without retry');
}
{
 const f=fixture(),old=f.deps.persist;f.deps.persist=raw=>{const r=old(raw);f.setClock(240000);return r;};runPayload(f.plan,f.deps);assert.equal(f.counts().produced,0);console.log('PASS: evidence cost charged before native invocation');
}
