// Offline deterministic metadata fixture: no Kafka/native clients or retained bodies.
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import {compileProfile} from './payload/adapter.mjs';
import {runPayload} from './driver.mjs';
const sha=s=>createHash('sha256').update(s).digest('hex');
const plan=compileProfile(JSON.parse(fs.readFileSync(new URL('./payload/sample.disabled.json',import.meta.url))),sha);
let ms=0;const events=[],queues={},next={},final={};
const result=runPayload(plan,{sha256:sha,now:()=>ms++,persist:raw=>{events.push(JSON.parse(raw));return {ok:true,durable:true,event_sha256:sha(raw)};},
 produce:(topic,key,value)=>{const offset=next[topic]??41;next[topic]=offset+1;(queues[topic]??=[]).push({topic,key,value,partition:0,offset});return {ok:true,topic,partition:0,offset};},
 consume:t=>({ok:true,messages:[queues[t].shift()]}),commit:t=>({ok:true})});
for(const [topic,end]of Object.entries(next))final[topic]={log_start:40,log_end:end,committed:end,members:0};
console.log(JSON.stringify({mode:'SYNTHETIC_OFFLINE_ONLY',plan,events,final,driver_result:result},null,2));
