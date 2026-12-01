// Pure admission policy; failures are fixed messages, never echo input/causes.
export const TOPICS=Object.freeze(['kaas-sbx-a-events','kaas-sbx-a-audit','kaas-sbx-b-events','kaas-sbx-b-audit']);
const require=(yes)=>{if(!yes)throw Error('r304_runtime_rejected');};
const uint=x=>Number.isSafeInteger(x)&&x>=0;
const hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
export function fixedProfile(p){
 require(p&&p.schema==='r3-payload-offline/v1'&&p.records?.length===8&&p.maximum_total_seconds===300&&p.send_cutoff_seconds===240&&p.maximum_original_value_bytes===10000000&&p.content==='seeded_ascii');
 require(['execution_enabled','deployment_enabled','workloads_enabled'].every(k=>p[k]===false));
 for(const topic of TOPICS){const records=p.records.filter(r=>r.topic===topic);require(records.length===2&&records[0].value_bytes===1000&&records[0].purpose==='control'&&records[1].value_bytes===2097152&&records[1].purpose==='boundary');}
 return p;
}
export function runtimeAdmission(r,plan,sourceDigest,identity,wall){
 const fields=['schema','mode','execution_authorized','deployment_authorized','authority_reference','profile','expected_plan_sha256','expected_source_manifest_sha256','expected_binary_sha256','image_reference','job_start_unix_ms','maximum_total_seconds','deletion_enabled','external_notifications_enabled','application_retries','required_acks'];
 require(r&&Object.keys(r).sort().join(',')===fields.sort().join(','));
 require(r?.schema==='r3-payload-runtime/v1'&&r.execution_authorized===true&&r.deployment_authorized===true&&r.mode==='ONE_BOUNDED_PAYLOAD_RUN');
 require(typeof r.authority_reference==='string'&&/^[A-Za-z0-9_ .:/-]{1,200}$/.test(r.authority_reference));
 require(r.expected_plan_sha256===plan.plan_sha256&&hex(sourceDigest)&&r.expected_source_manifest_sha256===sourceDigest);
 require(hex(r.expected_binary_sha256)&&identity?.ok===true&&identity.binary_sha256===r.expected_binary_sha256&&identity.mapping_id==='KAAS_R3_DATA_CONFLUENT_2_14_V2'&&identity.native_version==='2.14.0');
 require(typeof r.image_reference==='string'&&/^image-registry\.openshift-image-registry\.svc:5000\/kaas-demo\/[A-Za-z0-9_-]+@sha256:[a-f0-9]{64}$/.test(r.image_reference));
 require(uint(wall)&&uint(r.job_start_unix_ms)&&wall>=r.job_start_unix_ms&&wall-r.job_start_unix_ms<=45000&&r.maximum_total_seconds===300);
 require(r.deletion_enabled===false&&r.external_notifications_enabled===false&&r.application_retries===0&&r.required_acks==='all');
 return true;
}
export function baselineOK(s){
 require(s?.ok===true&&s.members===0&&s.membership_observed===true&&uint(s.log_start_offset)&&uint(s.log_end_offset)&&s.log_start_offset<=s.log_end_offset);
 // Existing canonical groups only; no offset reset, new group ACL or source seek.
 require((uint(s.committed_offset)&&s.committed_offset===s.log_end_offset)||(s.committed_offset===null&&s.log_start_offset===s.log_end_offset));
 return s.log_end_offset;
}
