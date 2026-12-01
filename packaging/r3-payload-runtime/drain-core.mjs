// Consume only the four exact retained boundary records from the original run.
// No producer method, seek, assignment override or offset reset is available here.
const TOPICS=['kaas-sbx-a-events','kaas-sbx-a-audit','kaas-sbx-b-events','kaas-sbx-b-audit'];
const require=ok=>{if(!ok)throw Error('R304_DRAIN_REJECTED');};
export function drainOriginal(config,plan,deps){
 let started=false,opened=false,closed=false,seal=null,last=0;const received=new Set(),committed=new Set(),samples=[];let stage='admission';
 const now=()=>{const n=deps.native.now();require(Number.isSafeInteger(n)&&n>=last&&n<295000);last=n;return n;};
 const result=()=>({status:stage==='complete'&&received.size===4&&committed.size===4&&closed&&seal?.ok===true&&seal.events===8?'ORIGINAL_FOUR_RECONCILED_REQUIRES_EXTERNAL_AUDIT':'INCOMPLETE_NO_RETRY',stage,source_run_id:config.source_run_id,drain_run_id:config.drain_run_id,received:received.size,committed:committed.size,produced:0,close_complete:closed,journal_seal:seal?.ok===true?{events:seal.events,bytes:seal.bytes,sha256:seal.sha256}:null,elapsed_ms:last,throttle_samples:samples,release_qualified:false});
 try{
  require(config.schema==='r3-payload-drain/v1'&&config.execution_authorized===true&&config.deployment_authorized===true&&config.producing_enabled===false&&config.deletion_enabled===false&&config.external_notifications_enabled===false);
  require(/^r3-payload-[A-Za-z0-9_-]{1,40}$/.test(config.drain_run_id)&&config.drain_run_id!==config.source_run_id);
  require(plan.run_id===config.source_run_id&&plan.plan_sha256===config.source_plan_sha256&&config.maximum_records===4&&config.maximum_total_seconds===300&&config.expected_offset===9&&config.expected_log_end===10);
  const records=plan.records.filter(r=>r.purpose==='boundary');require(records.length===4&&new Set(records.map(r=>r.topic)).size===4);
  for(const t of TOPICS)require(records.filter(r=>r.topic===t&&r.value_bytes===2097152&&r.id.startsWith(config.source_run_id+'/')).length===1);
  const id=deps.native.identity();require(id?.ok===true&&id.mapping_id==='KAAS_R3_DATA_CONFLUENT_2_14_V2'&&id.native_version==='2.14.0'&&id.binary_sha256===config.native_binary_sha256);
  require(Number.isSafeInteger(config.job_start_unix_ms)&&deps.wall()>=config.job_start_unix_ms&&deps.wall()-config.job_start_unix_ms<=45000);
  require(deps.native.start(config.job_start_unix_ms)?.ok===true);started=true;
  require(deps.native.openEvidence(config.drain_run_id,plan.plan_sha256)?.ok===true);opened=true;
  stage='baseline';const handles={};
  for(const topic of TOPICS){const s=deps.native.snapshot(topic,topic+'-group');require(s?.ok===true&&s.members===0&&s.membership_observed===true&&s.committed_offset===config.expected_offset&&s.log_end_offset===config.expected_log_end&&Number.isSafeInteger(s.log_start_offset)&&s.log_start_offset<=config.expected_offset);}
  for(const topic of TOPICS){const tenant=topic.startsWith('kaas-sbx-a-')?'kaas-sbx-a':'kaas-sbx-b';const c=deps.native.openConsumer(tenant+'-consumer',topic,topic+'-group');require(c?.ok===true);handles[topic]=c.handle;}
  stage='consume';
  while(received.size<4){
   require(now()<240000);const p=deps.native.consumeAny(TOPICS.map(t=>handles[t]));require(p?.ok===true&&Array.isArray(p.messages));
   for(const msg of p.messages){
    const r=records.find(r=>r.id===msg.key&&r.topic===msg.topic);require(r&&!received.has(r.id)&&msg.partition===0&&msg.offset===config.expected_offset&&typeof msg.value==='string'&&msg.value.length===r.value_bytes&&/^[\x00-\x7f]*$/.test(msg.value)&&deps.sha256(msg.value)===r.checksum);
    const alias=config.drain_run_id+'/'+r.id;
    function persist(type,fields){const raw=JSON.stringify({id:alias,type,elapsed_ms:now(),topic:r.topic,...fields,durable:true});const ack=deps.native.persistEvidence(raw);require(ack?.ok===true&&ack.durable===true&&ack.event_sha256===deps.sha256(raw));}
    persist('receipt',{partition:0,offset:msg.offset,value_bytes:r.value_bytes,checksum:r.checksum});received.add(r.id);
    require(now()<250000&&deps.native.commit(handles[r.topic])?.ok===true);committed.add(r.id);persist('commit',{partition:0,offset:msg.offset+1});
   }
  }
  stage='complete';
  for(const t of TOPICS){const stats=deps.native.throttleStats(handles[t]);if(stats?.ok===true)for(const sample of(stats.samples||[]).slice(-4))samples.push({topic:t,...sample});}
 }catch(_){stage='stopped_'+stage;}
 finally{
  if(started){try{const c=deps.native.closeAll();closed=c?.ok===true&&c.complete===true;}catch(_){closed=false;}}
  if(opened){try{seal=deps.native.closeEvidence();}catch(_){seal=null;}}
 }
 return result();
}
