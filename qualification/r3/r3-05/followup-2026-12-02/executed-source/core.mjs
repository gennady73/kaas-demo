// Pure finite schedule/ledger binder. Native/PVC/clock/logging are injected.
export const ROLES=['A1','A2','Bp','Ac','Bc'];
export const B_PHASES=[['baseline',45000,65000,163],['producer',65000,125000,245],['recovery',125000,145000,163],['consumer',145000,175000,245],['post',175000,200000,96],['tail',200000,240000,81]];
const must=x=>{if(!x)throw Error('R305_STOPPED');};
export const percentile95=a=>{must(a.length>0&&a.every(x=>Number.isFinite(x)&&x>=0));return [...a].sort((a,b)=>a-b)[Math.ceil(a.length*.95)-1];};
export function checkPlan(p){
 must(p.schema==='r305-plan/v1'&&/^r3-payload-[A-Za-z0-9_-]{1,33}$/.test(p.run_id));
 must(['events','audit'].some(s=>p.topic_A==='kaas-sbx-a-'+s)&&['events','audit'].some(s=>p.topic_B==='kaas-sbx-b-'+s));
 must(Number.isInteger(p.broker)&&p.broker>=0&&p.producer_quota===65536&&p.consumer_quota===262144&&p.request_percentage===5&&p.value_bytes===1000&&p.maximum_original_bytes===4000000&&p.planned_maximum_original_bytes===3993000&&p.maximum_seconds===300);
 must(p.deletion_enabled===false&&p.external_notifications_enabled===false&&p.application_retries===0&&Number.isSafeInteger(p.baseline_A)&&p.baseline_A>=0&&Number.isSafeInteger(p.baseline_B)&&p.baseline_B>=0);
 return true;
}
export function schedule(role){
 if(role==='A1'||role==='A2')return Array.from({length:2949},(_,i)=>65000+(i+.25+(role==='A2'?.5:0))*60000/2949);
 if(role==='Bp')return B_PHASES.flatMap(([,start,end,n])=>Array.from({length:n},(_,i)=>start+(i+.5)*(end-start)/n));
 return [];
}
export function payload(id,planHash,sha){return sha('r305|'+planHash+'|'+id).repeat(16).slice(0,1000);}
export function decodeId(id,p){
 for(const role of ['A1','A2','Bp']){const topic=role==='Bp'?p.topic_B:p.topic_A,prefix=p.run_id+'-'+role+'/'+topic+'/';if(!id.startsWith(prefix))continue;const parts=id.slice(prefix.length).split('/');if(parts.length!==2||!parts.every(x=>/^(0|[1-9][0-9]*)$/.test(x)))break;const seq=Number(parts[0]),offered=Number(parts[1]);if(!Number.isSafeInteger(seq)||seq<0||seq>=(role==='Bp'?993:1500)||!Number.isSafeInteger(offered)||offered<0||offered>=240000)break;return {role,topic,seq,offered};}
 throw Error('R305_STOPPED');
}
export function runRole(role,p,r,d){
 let started=false,journal=false,closed=false,seal=null,stage='admission',last=0,count=0,acks=0,receipts=0,commits=0,skipped=0,lastStats=0,pressureStart=null,pressureEnd=null;const observed=new Set(),base=role.startsWith('A')?p.baseline_A:p.baseline_B,topic=role.startsWith('A')?p.topic_A:p.topic_B,producer=['A1','A2','Bp'].includes(role),run=p.run_id+'-'+role,phaseValues={};
 const now=()=>{const n=d.native.now();must(Number.isSafeInteger(n)&&n>=last&&n<285000);last=n;return n;};
 const waitUntil=n=>{while(now()<n)d.wait(Math.min(n-last,500));};
 const persist=(id,type,fields={})=>{const raw=JSON.stringify({id,type,elapsed_ms:now(),topic,...fields,durable:true});const x=d.native.persistEvidence(raw);must(x?.ok===true&&x.durable===true&&x.event_sha256===d.sha(raw));};
 const stats=h=>{if(now()-lastStats<1000)return;lastStats=last;const result=d.native.throttleStats(h);must(result?.ok===true);for(const sample of result.samples||[])d.emit('THROTTLE',{role,principal:result.principal,topic,...sample});};
 try{
  checkPlan(p);must(ROLES.includes(role)&&r.schema==='r305-runtime/v1'&&r.execution_authorized===true&&r.deployment_authorized===true&&r.deletion_enabled===false&&r.external_notifications_enabled===false);
  const id=d.native.identity();must(id?.ok===true&&id.mapping_id==='KAAS_R3_DATA_CONFLUENT_2_14_V2'&&id.native_version==='2.14.0'&&id.binary_sha256===r.binary_sha256);must(Number.isSafeInteger(r.job_start_unix_ms)&&d.wall()>=r.job_start_unix_ms&&d.wall()-r.job_start_unix_ms<=45000);
  must(d.native.start(r.job_start_unix_ms)?.ok===true);started=true;must(d.native.openEvidence(run,r.plan_sha256)?.ok===true);journal=true;
  stage='baseline';const initial=d.native.snapshot(topic,topic+'-group');must(initial?.ok===true&&initial.members===0&&initial.membership_observed===true&&initial.committed_offset===base&&initial.log_end_offset===base&&initial.log_start_offset<=base&&now()<25000);
  if(producer){
   const principal=(role==='Bp'?'kaas-sbx-b':'kaas-sbx-a')+'-producer',opened=d.native.openProducer(principal,topic);must(opened?.ok===true);const h=opened.handle,cap=role==='Bp'?993:1500;stage='produce';
   for(const slot of schedule(role)){
    if(count>=cap)break;waitUntil(slot);const offered=now();if(offered>slot+5){skipped++;continue;}must(offered<(role==='Bp'?240000:125000));
    const key=run+'/'+topic+'/'+count+'/'+offered,value=payload(key,r.plan_sha256,d.sha);persist(key,'intent',{value_bytes:1000,checksum:d.sha(value)});count++;
    must(now()<250000);const invoke=now();if(pressureStart===null)pressureStart=invoke;const ack=d.native.produce(h,key,value),ackTime=now();must(ack?.ok===true&&ack.topic===topic&&ack.partition===0&&Number.isSafeInteger(ack.offset)&&ack.offset>=base&&ack.value_bytes===1000);acks++;
    persist(key,'ack',{partition:0,offset:ack.offset});pressureEnd=ackTime;d.emit('DELIVERY',{role,id:key,scheduled_ms:slot,offered_ms:offered,invoke_ms:invoke,ack_ms:ackTime,offset:ack.offset,value_bytes:1000});stats(h);
   }
   if(role!=='Bp')while(now()<130000){stats(h);d.wait(250);}stats(h);
  }else{
   if(role==='Bc'){waitUntil(30000);}else{waitUntil(145000);}
   stage='consume';let target=null;
   if(role==='Ac'){const snap=d.native.snapshot(topic,topic+'-group');must(snap?.ok===true&&snap.members===0&&snap.membership_observed===true&&snap.committed_offset===base&&snap.log_start_offset<=base&&Number.isSafeInteger(snap.log_end_offset)&&snap.log_end_offset>=base&&snap.log_end_offset-base<=3000);target=snap.log_end_offset-base;d.emit('BACKLOG',{role,topic,records:target,start_offset:base,end_offset:snap.log_end_offset,observed_ms:now()});}
   const principal=(role==='Ac'?'kaas-sbx-a':'kaas-sbx-b')+'-consumer',opened=d.native.openConsumer(principal,topic,topic+'-group');must(opened?.ok===true);const h=opened.handle;pressureStart=now();
   if(role==='Bc'){const pos=d.native.position(h);must(pos?.ok===true&&pos.position===base);}
   while(now()<260000){
    if(role==='Ac'&&receipts===target)break;
    const polled=d.native.consume(h);must(polled?.ok===true&&Array.isArray(polled.messages));stats(h);
    for(const msg of polled.messages){
     const decoded=decodeId(msg.key,p);must(decoded.topic===topic&&msg.topic===topic&&msg.partition===0&&Number.isSafeInteger(msg.offset)&&msg.offset===base+receipts&&!observed.has(msg.key)&&typeof msg.value==='string'&&msg.value.length===1000&&msg.value===payload(msg.key,r.plan_sha256,d.sha));must(role==='Ac'?decoded.role!=='Bp':decoded.role==='Bp');
     const received=now(),alias=run+'/'+msg.key,latency=received-decoded.offered;must(latency>=0);persist(alias,'receipt',{partition:0,offset:msg.offset,value_bytes:1000,checksum:d.sha(msg.value)});observed.add(msg.key);receipts++;must(now()<270000&&d.native.commit(h)?.ok===true);commits++;persist(alias,'commit',{partition:0,offset:msg.offset+1});pressureEnd=now();
     if(role==='Bc'){
      must(latency<=5000);const phase=B_PHASES.find(([,a,b])=>decoded.offered>=a&&decoded.offered<b)?.[0];must(phase);(phaseValues[phase]??=[]).push(latency);
      const baseline=phaseValues.baseline||[];if(phase!=='baseline'&&baseline.length>=30&&phaseValues[phase].length>=30)must(percentile95(phaseValues[phase])<=Math.max(2*percentile95(baseline),1000));
     }else d.wait(3);
    }
    if(role==='Bc'&&now()>=245000&&polled.messages.length===0){const snap=d.native.snapshot(topic,topic+'-group');must(snap?.ok===true&&snap.members===1&&snap.membership_observed===true&&snap.committed_offset===base+receipts&&snap.log_end_offset>=base&&snap.log_end_offset-base<=993);if(snap.log_end_offset===snap.committed_offset)break;}
   }
   if(role==='Ac')must(receipts===target);else{const snap=d.native.snapshot(topic,topic+'-group');must(snap?.ok===true&&snap.log_end_offset===base+receipts&&snap.committed_offset===snap.log_end_offset);}
   must(receipts===commits);stats(h);
  }
  stage='complete';
 }catch(_){stage='stopped_'+stage;}
 finally{
  if(started){try{const x=d.native.closeAll();closed=x?.ok===true&&x.complete===true;}catch(_){closed=false;}}
  if(journal){try{seal=d.native.closeEvidence();}catch(_){seal=null;}}
 }
 if(started){try{const ended=d.native.now();if(Number.isSafeInteger(ended)&&ended>=last)last=ended;else closed=false;}catch(_){closed=false;}}
 const complete=last<295000&&stage==='complete'&&closed&&seal?.ok===true&&seal.events===2*(producer?acks:commits)&&(!producer||count===acks);
 return {schema:'r305-role-result/v1',role,run_id:run,status:complete?'ROLE_FINISHED_REQUIRES_EXTERNAL_AUDIT':'INCOMPLETE_STOPPED_NO_RETRY',stage,admitted:count,acknowledged:acks,received:receipts,committed:commits,skipped_slots:skipped,pressure_start_ms:pressureStart,pressure_end_ms:pressureEnd,elapsed_ms:last,close_complete:closed,journal_seal:seal?.ok===true?{events:seal.events,bytes:seal.bytes,sha256:seal.sha256}:null,release_qualified:false};
}
