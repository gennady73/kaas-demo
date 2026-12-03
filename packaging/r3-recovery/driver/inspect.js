// Metadata only: no producer, assignment, consumer, commit or offset reset.
import native from 'k6/x/kaasr3data';import exec from 'k6/execution';
const r=JSON.parse(open('/recovery/runtime.json'));
export const options={scenarios:{inspect:{executor:'shared-iterations',vus:1,iterations:1,maxDuration:'80s',gracefulStop:'0s'}}};
export default function(){
 if(r.execution_enabled!==true||r.phase!=='inspect'||native.start(r.worker_start_ms)?.ok!==true)exec.test.abort('R307_INSPECT_DISABLED');
 const offsets={};
 for(const topic of ['kaas-sbx-a-events','kaas-sbx-b-events']){const s=native.snapshot(topic,topic+'-group');if(s?.ok!==true||s.membership_observed!==true||s.members!==0)exec.test.abort('R307_INSPECT_FAILED');offsets[topic]={log_start:s.log_start_offset,log_end:s.log_end_offset,committed:s.committed_offset,members:s.members};}
 console.log('R307_OFFSETS '+JSON.stringify(offsets));
}
