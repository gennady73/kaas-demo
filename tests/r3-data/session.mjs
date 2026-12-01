import {compileProfile} from './payload/adapter.mjs';
import {fixedProfile,runtimeAdmission,baselineOK,TOPICS} from './runtime-policy.mjs';
import {runPayloadBatch} from './driver-batch.mjs';

// No IO until runtime authorization, exact source/executable pins and finite
// profile validate. Native Start validates all four mounted credentials and CA.
export function executePayload(runtime,deps){
 let started=false,journal=false,plan,driver={status:'NOT_STARTED',attempted:0,acknowledged:0,received:0,committed:0,expected_records:8,expected_value_bytes:8392608};
 let closed={ok:false,complete:false},seal=null,completion=null,completionReceipt=null;
 try{
  if(runtime?.execution_authorized!==true||runtime?.deployment_authorized!==true)throw Error('disabled');
  fixedProfile(runtime.profile);plan=compileProfile(runtime.profile,deps.sha256,true);
  runtimeAdmission(runtime,plan,deps.sourceDigest,deps.native.identity(),deps.wall());
  if(deps.native.start(runtime.job_start_unix_ms)?.ok!==true)throw Error('startup');started=true;
  if(deps.native.openEvidence(plan.run_id,plan.plan_sha256)?.ok!==true)throw Error('evidence');journal=true;
  const initial={},producer={},consumer={};
  for(const topic of TOPICS)initial[topic]=baselineOK(deps.native.snapshot(topic,topic+'-group'));
  for(const topic of TOPICS){
   const owner=topic.startsWith('kaas-sbx-a-')?'kaas-sbx-a':'kaas-sbx-b';
   let result=deps.native.openProducer(owner+'-producer',topic);if(result?.ok!==true)throw Error('producer');producer[topic]=result.handle;
   result=deps.native.openConsumer(owner+'-consumer',topic,topic+'-group');if(result?.ok!==true)throw Error('consumer');consumer[topic]=result.handle;
  }
  const positioned=deps.native.positions(TOPICS.map(t=>consumer[t]));
  if(positioned?.ok!==true||positioned.complete!==true||positioned.positions?.length!==4)throw Error('assignment');
  for(const topic of TOPICS){const rows=positioned.positions.filter(r=>r.handle===consumer[topic]);if(rows.length!==1||rows[0].ok!==true||rows[0].position!==initial[topic])throw Error('initial_position');}
  driver=runPayloadBatch(plan,{sha256:deps.sha256,now:()=>deps.native.now(),persist:raw=>deps.native.persistEvidence(raw),
   produceBatch:rows=>deps.native.produceBatch(rows.map(r=>producer[r.topic]),rows.map(r=>r.id),rows.map(r=>r.value)),
   consumeAny:()=>deps.native.consumeAny(TOPICS.map(t=>consumer[t])),commit:t=>deps.native.commit(consumer[t])});
 }catch(_){driver={...driver,status:'INCOMPLETE_STOPPED_NO_RETRY'};}
 finally{
  if(started){try{closed=deps.native.closeAll();}catch(_){closed={ok:false,complete:false};}}
  if(journal){
   try{seal=deps.native.closeEvidence();}catch(_){seal=null;}
   if(seal?.ok===true){
    try{completion={schema:'r3-payload-completion/v1',run_id:plan.run_id,plan_sha256:plan.plan_sha256,binary_sha256:runtime.expected_binary_sha256,source_manifest_sha256:deps.sourceDigest,driver,close_complete:closed?.ok===true&&closed.complete===true,journal_seal:{events:seal.events,bytes:seal.bytes,sha256:seal.sha256},elapsed_ms:deps.native.now(),runtime_acceptance:'REQUIRES_EXTERNAL_AUDIT'};
     const raw=JSON.stringify(completion),saved=deps.native.finishRun(raw);
     if(saved?.ok!==true||saved.durable!==true||saved.sha256!==deps.sha256(raw)||saved.bytes!==raw.length)completion=null;
     else completionReceipt={bytes:saved.bytes,sha256:saved.sha256};
    }catch(_){completion=null;}
   }
  }
 }
 const complete=driver.status==='DRIVER_COMPLETE_REQUIRES_EXTERNAL_AUDIT'&&closed?.ok===true&&closed.complete===true&&completion!==null;
 return {status:complete?'RUNTIME_COMPLETE_REQUIRES_EXTERNAL_AUDIT':'INCOMPLETE_STOPPED_NO_RETRY',run_id:plan?.run_id??null,driver,close_complete:closed?.ok===true&&closed.complete===true,completion_persisted:completion!==null,completion_receipt:completionReceipt,live_acceptance:'NOT_ASSESSED'};
}
