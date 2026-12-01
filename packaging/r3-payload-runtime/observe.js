// Metadata only. No subscription, assignment, produce, commit, reset or value IO.
import native from 'k6/x/kaasr3data';
import exec from 'k6/execution';
export const options={scenarios:{metadata:{executor:'shared-iterations',vus:1,iterations:1,maxDuration:'70s',gracefulStop:'0s'}}};
export default function(){
 if(native.start(Date.now())?.ok!==true)exec.test.abort('R304_OBSERVATION_START_FAILED');
 const rows={};
 for(const topic of ['kaas-sbx-a-events','kaas-sbx-a-audit','kaas-sbx-b-events','kaas-sbx-b-audit']){
  const r=native.snapshot(topic,topic+'-group');
  if(r?.ok!==true||r.membership_observed!==true)exec.test.abort('R304_METADATA_OBSERVATION_FAILED');
  rows[topic]={log_start:r.log_start_offset,log_end:r.log_end_offset,committed:r.committed_offset,members:r.members};
 }
 console.log('R304_METADATA '+JSON.stringify(rows));
}
