import native from 'k6/x/kaasr3data';import crypto from 'k6/crypto';import exec from 'k6/execution';import {sleep}from 'k6';import {runPhase,checkPlan}from './core.mjs';
const root=__ENV.R307_ROOT||'/recovery',sha=x=>crypto.sha256(x,'hex'),raw=open(root+'/plan.json'),p=JSON.parse(raw),r=JSON.parse(open(root+'/runtime.json')),manifest=JSON.parse(open(root+'/sources.json'));
for(const name of ['identity','start','snapshot','openEvidence','persistEvidence','openProducer','produce','openConsumer','consume','commit','closeAll','closeEvidence'])if(typeof native[name]!=='function')throw Error('R307_ABI_MISMATCH');
checkPlan(p);if(sha(raw)!==r.plan_sha256||r.execution_enabled!==true||__ENV.K6_OUT||__ENV.K6_HTTP_DEBUG)throw Error('R307_DISABLED_OR_UNPINNED');
for(const [name,hash]of Object.entries(manifest))if(sha(open(root+'/'+name))!==hash)throw Error('R307_SOURCE_MISMATCH');
export const options={scenarios:{a:{executor:'per-vu-iterations',vus:1,iterations:1,exec:'a',maxDuration:'110s',gracefulStop:'0s'},b:{executor:'per-vu-iterations',vus:1,iterations:1,exec:'b',maxDuration:'110s',gracefulStop:'0s'}}};
function run(t){const result=runPhase(r.phase,t,p,r,{native,sha,wall:()=>Date.now(),wait:ms=>sleep(ms/1000)});console.log('R307_RESULT '+JSON.stringify(result));if(result.status!=='PHASE_COMPLETE_REQUIRES_AUDIT')exec.test.abort('R307_STOPPED_NO_RETRY');}
export function a(){run('a');}export function b(){run('b');}
