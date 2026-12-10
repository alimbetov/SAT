import test from "node:test";
import assert from "node:assert/strict";
import {equation,quadratic,triangle,diceProbability,stats,bubbleFrames,binaryFrames,structureStep,fractionModel,guidedEquation,regression} from "../src/main/resources/static/labs-model.mjs";
test("equations including zero coefficient",()=>{assert.deepEqual(equation(3,4,19),{kind:"one",x:5});assert.equal(equation(0,1,1).kind,"all");assert.equal(equation(0,1,2).kind,"none");});
test("quadratic vertex and discriminant",()=>{assert.deepEqual(quadratic(1,-4,3),{d:4,vertex:{x:2,y:-1}});assert.equal(quadratic(0,1,2).vertex,null);});
test("triangle and dice distribution",()=>{const r=triangle(10,30);assert.ok(Math.abs(r.opposite-5)<1e-9);assert.equal(diceProbability(7).count,6);assert.equal(Array.from({length:11},(_,i)=>diceProbability(i+2).count).reduce((a,b)=>a+b),36);});
test("statistics",()=>assert.deepEqual(stats([9,1,3,7,5]),{mean:5,median:5,range:8}));
test("bubble sort includes every comparison and swap decision",()=>{const f=bubbleFrames([7,3,5,1,8]);assert.deepEqual(f.at(-1).values,[1,3,5,7,8]);assert.equal(f.filter(x=>x.kind==="compare").length,10);assert.deepEqual(bubbleFrames([2,1,2]).at(-1).values,[1,2,2]);});
test("binary search found and absent",()=>{assert.equal(binaryFrames([1,4,7],4).at(-1).kind,"found");assert.equal(binaryFrames([1,4,7],2).at(-1).kind,"missing");});
test("stack LIFO queue FIFO and bounds",()=>{assert.deepEqual(structureStep([1,2],"stack","remove"),{values:[1],kind:"removed",value:2});assert.deepEqual(structureStep([1,2],"queue","remove"),{values:[2],kind:"removed",value:1});assert.equal(structureStep([],"queue","remove").kind,"empty");assert.equal(structureStep([],"stack","add",100).kind,"invalid");});

test('fraction exact arithmetic and invalid division',()=>{for(const [op,n,d] of [['add',7,8],['subtract',5,8],['multiply',3,32],['divide',6,1]]){const r=fractionModel(3,4,1,8,op);assert.deepEqual([r.n,r.d],[n,d]);}assert.equal(fractionModel(1,2,0,3,'divide').kind,'undefined');assert.deepEqual([fractionModel(1,4,3,4,'subtract').n,fractionModel(1,4,3,4,'subtract').d],[-1,2]);assert.throws(()=>fractionModel(1,0,1,2,'add'));});

test('guided equation exact rational and degenerate branches',()=>{assert.deepEqual(guidedEquation(3,7,0,22),{kind:'one',coefficient:3,constant:15,n:5,den:1,left:22,right:22});assert.deepEqual(guidedEquation(1,0,3,1),{kind:'one',coefficient:-2,constant:1,n:-1,den:2,left:-1,right:-1});assert.equal(guidedEquation(2,3,2,3).kind,'all');assert.equal(guidedEquation(2,3,2,4).kind,'none');assert.throws(()=>guidedEquation(1,0,0,25));});

test("regression signed residuals and least squares",()=>{
 const p=[[0,1],[1,3],[2,5]];
 assert.deepEqual(regression(p,2,1),{residuals:[0,0,0],sse:0,rmse:0,best:{slope:2,intercept:1}});
 const r=regression(p,1,2);assert.deepEqual(r.residuals,[-1,0,1]);assert.equal(r.sse,2);assert.ok(Math.abs(r.rmse-Math.sqrt(2/3))<1e-12);
 assert.equal(regression([[1,2],[1,4]],1,0).best,null);
 assert.throws(()=>regression([],1,0));assert.throws(()=>regression([[0,NaN],[1,2]],1,0));
 const q=[[1,3],[2,6],[3,6],[4,10],[5,11],[6,14],[7,15]],b=regression(q,2,1).best;
 assert.ok(regression(q,b.slope,b.intercept).sse<=regression(q,2,1).sse);
});
