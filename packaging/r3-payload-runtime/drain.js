import native from 'k6/x/kaasr3data';
import crypto from 'k6/crypto';
import exec from 'k6/execution';
import {drainOriginal} from './drain-core.mjs';
const root=__ENV.R3_DRAIN_ROOT||'/drain';
const config=JSON.parse(open(root+'/config.json')),planRaw=open(root+'/old-plan.json'),sha=s=>crypto.sha256(s,'hex');
if(__ENV.K6_OUT||__ENV.K6_HTTP_DEBUG||sha(planRaw)!==config.source_plan_file_sha256)throw Error('R304_DRAIN_SOURCE_REJECTED');
export const options={scenarios:{drain:{executor:'shared-iterations',vus:1,iterations:1,maxDuration:'285s',gracefulStop:'0s'}}};
export default function(){const result=drainOriginal(config,JSON.parse(planRaw),{native,sha256:sha,wall:()=>Date.now()});console.log('R304_DRAIN '+JSON.stringify(result));if(result.status!=='ORIGINAL_FOUR_RECONCILED_REQUIRES_EXTERNAL_AUDIT')exec.test.abort('R304_DRAIN_INCOMPLETE_NO_RETRY');}
