import assert from 'node:assert/strict';import {checkPlan}from './core.mjs';import fs from 'node:fs';
const p=JSON.parse(fs.readFileSync(new URL('../plan.json',import.meta.url)));assert.equal(checkPlan(p),true);assert.notEqual(p.baseline_A,p.baseline_B);
for(const field of ['baseline_A','baseline_B'])for(const value of [true,-1,1.5,Number.MAX_SAFE_INTEGER+1])assert.throws(()=>checkPlan({...p,[field]:value}));
console.log('PASS independent nonnegative safe-integer offsets; 8 invalid cases rejected; no equality/reset assumption');
