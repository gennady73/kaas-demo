// Recovery-specific finite worker. All IO is injected; faults never run here.
const must=(x,why='R307_REJECTED')=>{if(!x)throw Error(why);};
export function checkPlan(p){
 must(p.schema==='r307-driver-plan/v1'&&/^r3-payload-[A-Za-z0-9_-]{1,25}$/.test(p.run_id));
 must(p.record_bytes===1024&&p.seed_count===16&&p.probe_count===1&&p.max_value_bytes===34816);
 must(p.worker_seconds===120&&p.recovery_seconds===900&&p.stable_seconds===60&&p.srs_seconds===10800);
 must(p.deletion_enabled===false&&p.external_notifications_enabled===false);
 for(const t of ['a','b']){must(Number.isSafeInteger(p.baselines[t])&&p.baselines[t]>=0&&Number.isSafeInteger(p.baselines[t]+17));}
 return true;
}
export const key=(p,t,i)=>`${p.run_id}/${t}/${i}`;
export const value=(p,t,i,hash,sha)=>sha(hash+'|'+key(p,t,i)).repeat(16);
export function runPhase(phase,t,p,r,d){
 let started=false,journal=false,closed=false,seal=null,initial=null,last=0,stage='admission',acks=0,received=0,committed=0;
 const topic=`kaas-sbx-${t}-events`,group=topic+'-group',base=p.baselines?.[t],run=p.run_id+'-'+phase+'-'+t;
 const now=()=>{let n=d.native.now();must(Number.isSafeInteger(n)&&n>=last&&n<110000,'worker_deadline');last=n;return n;};
 const persist=(i,type,fields)=>{const raw=JSON.stringify({id:run+'/'+key(p,t,i),type,elapsed_ms:now(),topic,durable:true,...fields});const x=d.native.persistEvidence(raw);must(x?.ok===true&&x.durable===true&&x.event_sha256===d.sha(raw),'journal');};
 const snapshot=(end,members=0)=>{const x=d.native.snapshot(topic,group);must(x?.ok===true&&x.membership_observed===true&&x.members===members&&x.committed_offset===base&&x.log_end_offset===end&&x.log_start_offset<=base,'snapshot');return x;};
 try{
  checkPlan(p);must(['seed','recover'].includes(phase)&&['a','b'].includes(t));must(r.execution_enabled===true&&r.phase===phase&&r.deletion_enabled===false&&r.external_notifications_enabled===false);
  must(Number.isSafeInteger(r.worker_start_ms)&&d.wall()>=r.worker_start_ms&&d.wall()-r.worker_start_ms<=45000);
  const identity=d.native.identity();must(identity?.ok===true&&identity.mapping_id==='KAAS_R3_DATA_CONFLUENT_2_14_V2'&&identity.native_version==='2.14.0'&&identity.binary_sha256===r.binary_sha256,'identity');
  must(d.native.start(r.worker_start_ms)?.ok===true);started=true;must(d.native.openEvidence(run,r.plan_sha256)?.ok===true);journal=true;
  stage='baseline';initial=snapshot(base+(phase==='seed'?0:16));
  stage='produce';const prod=d.native.openProducer('kaas-sbx-'+t+'-producer',topic);must(prod?.ok===true);
  const indices=phase==='seed'?Array.from({length:16},(_,i)=>i):[16];
  for(const i of indices){const v=value(p,t,i,r.plan_sha256,d.sha);must(v.length===1024);const checksum=d.sha(v);persist(i,'intent',{value_bytes:1024,checksum});const ack=d.native.produce(prod.handle,key(p,t,i),v);must(ack?.ok===true&&ack.topic===topic&&ack.partition===0&&ack.offset===base+i&&ack.value_bytes===1024,'ack');acks++;persist(i,'ack',{partition:0,offset:ack.offset});}
  if(phase==='seed'){snapshot(base+16);}else{
   stage='consume';const cons=d.native.openConsumer('kaas-sbx-'+t+'-consumer',topic,group);must(cons?.ok===true); // A backlog is present: Position() may poll a record. Validate the first actual receipt instead.
   while(received<17){now();const batch=d.native.consume(cons.handle);must(batch?.ok===true&&Array.isArray(batch.messages)&&batch.messages.length<=1,'consume');
    for(const msg of batch.messages){const i=received;must(i<17&&msg.topic===topic&&msg.partition===0&&msg.offset===base+i&&msg.key===key(p,t,i)&&msg.value===value(p,t,i,r.plan_sha256,d.sha),'received_integrity');persist(i,'receipt',{partition:0,offset:msg.offset,value_bytes:1024,checksum:d.sha(msg.value)});received++;must(d.native.commit(cons.handle)?.ok===true,'commit');committed++;persist(i,'commit',{partition:0,offset:msg.offset+1});}
    if(!batch.messages.length)d.wait(10);
   }
  }
  stage='complete';
 }catch(e){stage='stopped_'+stage;}
 finally{
  if(started){try{const x=d.native.closeAll();closed=x?.ok===true&&x.complete===true;}catch(_){}}
  if(journal){try{seal=d.native.closeEvidence();}catch(_){}}
 }
 const expected=phase==='seed'?32:36,ok=stage==='complete'&&closed&&seal?.ok===true&&seal.events===expected;
 return {schema:'r307-phase-result/v1',tenant:t,phase,run_id:run,status:ok?'PHASE_COMPLETE_REQUIRES_AUDIT':'STOPPED_NO_RETRY',stage,acks,received,committed,elapsed_ms:last,initial_snapshot:initial,close_complete:closed,journal_seal:seal?.ok===true?{events:seal.events,bytes:seal.bytes,sha256:seal.sha256}:null};
}
