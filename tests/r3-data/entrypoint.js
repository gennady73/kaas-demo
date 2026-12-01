import exec from 'k6/execution';
import crypto from 'k6/crypto';
import {Counter} from 'k6/metrics';
import native from 'k6/x/kaasr3data';
import {executePayload} from './session.mjs';
import {strictJSON} from './strict-json.mjs';
const root=__ENV.R3_SOURCE_ROOT||'.';
if(__ENV.K6_OUT||__ENV.K6_HTTP_DEBUG)throw Error('r304_external_output_disabled');
const runtime=strictJSON(open(__ENV.R3_RUNTIME_FILE||root+'/runtime.disabled.json'));
const sourceRaw=open(root+'/source-manifest.json'),manifest=strictJSON(sourceRaw),sha=s=>crypto.sha256(s,'hex');
const expected=['entrypoint.js','session.mjs','runtime-policy.mjs','driver-batch.mjs','core.mjs','payload/adapter.mjs','strict-json.mjs'];
if(manifest.schema!=='r3-payload-sources/v1'||Object.keys(manifest.files).sort().join(',')!==expected.sort().join(','))throw Error('r304_source_manifest_rejected');
for(const name of expected)if(sha(open(root+'/'+name))!==manifest.files[name])throw Error('r304_source_pin_rejected');
export const options={scenarios:{bounded:{executor:'shared-iterations',vus:1,iterations:1,maxDuration:'285s',gracefulStop:'0s'}},thresholds:{r304_complete:['count==1'],r304_failed:['count==0']}};
const complete=new Counter('r304_complete'),failed=new Counter('r304_failed');
export default function(){
 complete.add(0);failed.add(0);
 if(runtime.execution_authorized!==true||runtime.deployment_authorized!==true){failed.add(1);exec.test.abort('R304_EXECUTION_DISABLED');return;}
 const result=executePayload(runtime,{native,sha256:sha,sourceDigest:sha(sourceRaw),wall:()=>Date.now()});
 console.log(JSON.stringify(result));
 if(result.status==='RUNTIME_COMPLETE_REQUIRES_EXTERNAL_AUDIT')complete.add(1);else{failed.add(1);exec.test.abort('R304_INCOMPLETE_NO_RETRY');}
}
