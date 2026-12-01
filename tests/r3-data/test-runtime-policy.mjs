import assert from 'node:assert/strict';
import fs from 'node:fs';
import {runtimeAdmission,fixedProfile,baselineOK} from './runtime-policy.mjs';
import {strictJSON} from './strict-json.mjs';
const profile=JSON.parse(fs.readFileSync(new URL('./payload/sample.disabled.json',import.meta.url)));
const hex='a'.repeat(64),plan={plan_sha256:hex},identity={ok:true,binary_sha256:hex,mapping_id:'KAAS_R3_DATA_CONFLUENT_2_14_V2',native_version:'2.14.0'};
const make=()=>({schema:'r3-payload-runtime/v1',mode:'ONE_BOUNDED_PAYLOAD_RUN',execution_authorized:true,deployment_authorized:true,authority_reference:'synthetic/LOCAL_ONLY',profile,expected_plan_sha256:hex,expected_source_manifest_sha256:hex,expected_binary_sha256:hex,image_reference:'image-registry.openshift-image-registry.svc:5000/kaas-demo/fixture@sha256:'+hex,job_start_unix_ms:1000,maximum_total_seconds:300,deletion_enabled:false,external_notifications_enabled:false,application_retries:0,required_acks:'all'});
assert.equal(runtimeAdmission(make(),plan,hex,identity,2000),true);
for(const [key,value]of [['execution_authorized','true'],['deployment_authorized',false],['expected_plan_sha256','b'.repeat(64)],['application_retries',1],['deletion_enabled',true],['external_notifications_enabled',true],['job_start_unix_ms',true],['image_reference','public.example/unpinned:latest'],['password','synthetic']]){const r=make();r[key]=value;assert.throws(()=>runtimeAdmission(r,plan,hex,identity,2000));}
assert.throws(()=>runtimeAdmission(make(),plan,hex,{...identity,native_version:'2.13.0'},2000));assert.throws(()=>runtimeAdmission(make(),plan,hex,identity,46001));
assert.throws(()=>strictJSON('{"execution_authorized":false,"execution_authorized":true}'));assert.equal(fixedProfile(profile),profile);
for(const size of [2097153,true,-1]){const p=JSON.parse(JSON.stringify(profile));p.records[4].value_bytes=size;assert.throws(()=>fixedProfile(p));}
assert.equal(baselineOK({ok:true,membership_observed:true,members:0,log_start_offset:41,log_end_offset:41,committed_offset:null}),41);
for(const s of [{members:1},{members:false},{committed_offset:40},{log_start_offset:42}])assert.throws(()=>baselineOK({ok:true,membership_observed:true,members:0,log_start_offset:41,log_end_offset:41,committed_offset:41,...s}));
console.log('PASS runtime admission, exact finite profile,duplicate JSON keys,nonzero/quiescent offsets; no clients');
