// Bounded dependency-injected payload driver. No imports of Kafka, HTTP, files or credentials.
// Only a later explicitly armed runtime may supply native and durable-journal callbacks.
import {generateRecord,verifyReceipt} from './payload/adapter.mjs';
const fail=()=>{throw Error('r3_data_stopped');};
export function runPayload(plan,d){
 let last=0,stopped=false;const attempted=new Set(),acks=new Map(),received=new Set();
 function now(){const n=d.now();if(!Number.isSafeInteger(n)||n<last||n>=300000)fail();last=n;return n;}
 function beforeMutation(){if(stopped||now()>=270000)fail();}
 function persist(event){const raw=JSON.stringify({...event,durable:true}),ack=d.persist(raw);if(ack?.ok!==true||ack?.durable!==true||ack.event_sha256!==d.sha256(raw)){stopped=true;fail();}}
 function base(r,type,extra={}){return {id:r.id,type,elapsed_ms:now(),topic:r.topic,...extra};}
 try{
  for(const r of plan.records){
   beforeMutation();const message=generateRecord(plan,r.id,d.sha256);
   if(now()>=plan.send_cutoff_seconds*1000)fail();
   persist(base(r,'intent',{value_bytes:r.value_bytes,checksum:r.checksum}));
   // Hashing/evidence latency counts. A persisted intent is not proof of invocation.
   if(now()>=plan.send_cutoff_seconds*1000)fail();
   attempted.add(r.id);const ack=d.produce(r.topic,message.key,message.value);
   if(ack?.ok!==true||ack.topic!==r.topic||ack.partition!==0||!Number.isSafeInteger(ack.offset)||ack.offset<0)fail();
   acks.set(r.id,ack.offset);persist(base(r,'ack',{partition:0,offset:ack.offset}));
  }
  for(const topic of [...new Set(plan.records.map(r=>r.topic))]){
   while(plan.records.some(r=>r.topic===topic&&!received.has(r.id))){
    beforeMutation();const result=d.consume(topic);if(result?.ok!==true||!Array.isArray(result.messages))fail();
    for(const message of result.messages){
     const r=plan.records.find(r=>r.id===message.key&&r.topic===topic);
     if(!r||received.has(r.id))fail();
     const receipt=verifyReceipt(plan,r.id,message,d.sha256);
     if(receipt.offset!==acks.get(r.id))fail();
     persist(base(r,'receipt',{partition:receipt.partition,offset:receipt.offset,value_bytes:receipt.value_bytes,checksum:receipt.checksum}));
     beforeMutation();const commit=d.commit(topic);if(commit?.ok!==true)fail();
     persist(base(r,'commit',{partition:receipt.partition,offset:receipt.offset+1}));received.add(r.id);
    }
   }
  }
  return {status:'DRIVER_FINISHED_REQUIRES_EXTERNAL_OFFSET_AND_CUSTODY_AUDIT',attempted:attempted.size,received:received.size,runtime_acceptance:'NOT_ASSESSED'};
 }catch(_){stopped=true;return {status:'INCOMPLETE_STOPPED_NO_RETRY',attempted:attempted.size,acknowledged:acks.size,received:received.size,runtime_acceptance:'NOT_ASSESSED'};}
}
