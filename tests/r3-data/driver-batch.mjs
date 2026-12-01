// Four producer handles overlap, with one process-wide finite eight-ID budget.
// No network/files/credentials here; SDK and durable journal are injected.
import {generateRecord,verifyReceipt} from './payload/adapter.mjs';
const stop=()=>{throw Error('r304_stopped');};
export function runPayloadBatch(plan,d){
 const attempted=new Set(),acks=new Map(),received=new Set(),offsets=new Set();let last=0,committed=0;
 const result=status=>({status,attempted:attempted.size,acknowledged:acks.size,received:received.size,committed,expected_records:8,expected_value_bytes:8392608});
 function now(){const value=d.now();if(!Number.isSafeInteger(value)||value<last||value>=295000)stop();last=value;return value;}
 function admission(cutoff){if(now()>=cutoff)stop();}
 function emit(record,type,fields={}){
  const event={id:record.id,type,elapsed_ms:now(),topic:record.topic,...fields,durable:true},raw=JSON.stringify(event),ack=d.persist(raw);
  if(ack?.ok!==true||ack.durable!==true||ack.event_sha256!==d.sha256(raw))stop();
 }
 try{
  if(plan.records.length!==8||plan.planned_original_value_bytes!==8392608)stop();
  const records=plan.records.map(r=>generateRecord(plan,r.id,d.sha256));
  for(const r of records){admission(240000);emit(r,'intent',{value_bytes:r.value_bytes,checksum:r.checksum});}
  admission(240000);for(const r of records)attempted.add(r.id);
  const batch=d.produceBatch(records);
  if(batch?.ok!==true||!Array.isArray(batch.outcomes)||batch.outcomes.length!==8)stop();
  const seen=new Set();
  for(const response of batch.outcomes){
   const r=records.find(r=>r.id===response.id);if(!r||seen.has(r.id))stop();seen.add(r.id);
   if(response.ok!==true)continue;
   if(response.topic!==r.topic||response.partition!==0||!Number.isSafeInteger(response.offset)||response.offset<0||response.value_bytes!==r.value_bytes)stop();
   const position=r.topic+'/'+response.offset;if(offsets.has(position))stop();offsets.add(position);
   acks.set(r.id,response.offset);emit(r,'ack',{partition:0,offset:response.offset});
  }
  if(batch.complete!==true||acks.size!==8)stop();
  while(received.size<8){
   admission(270000);const polled=d.consumeAny();if(polled?.ok!==true||!Array.isArray(polled.messages))stop();
   for(const msg of polled.messages){
    const r=records.find(r=>r.id===msg.key&&r.topic===msg.topic);if(!r||received.has(r.id))stop();
    const receipt=verifyReceipt(plan,r.id,msg,d.sha256);if(receipt.offset!==acks.get(r.id))stop();
    emit(r,'receipt',{partition:0,offset:receipt.offset,value_bytes:receipt.value_bytes,checksum:receipt.checksum});received.add(r.id);
    admission(270000);if(d.commit(r.topic)?.ok!==true)stop();committed++;
    emit(r,'commit',{partition:0,offset:receipt.offset+1});
   }
  }
  return result('DRIVER_COMPLETE_REQUIRES_EXTERNAL_AUDIT');
 }catch(_){return result('INCOMPLETE_STOPPED_NO_RETRY');}
}
