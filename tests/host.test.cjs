const test = require("node:test");
const assert = require("node:assert/strict");
const {Transport,Entry}=require("../plugins/turntable/skills/integrate-25d/scripts/host.js");

test("transport emits completion once, only on play through",()=>{
  let count=0;
  const t=new Transport(2,()=>count++);
  t.seek(1); assert.equal(count,0);
  t.play(); assert.equal(t.phase,0);
  t.speed=.5; t.tick(2); assert.equal(t.phase,.5);
  t.pause(); t.tick(4); assert.equal(t.phase,.5);
  t.play(); t.tick(2); t.tick(3);assert.equal(count,1);
  assert.equal(t.index(12),11);
  t.replay(); t.tick(4); assert.equal(count,2);
});
test("entry is edge-triggered and handles spawning inside",()=>{
  const entry=new Entry(true);
  assert.deepEqual([true,false,true,true,true,false,true].map(v=>entry.update(v)),
    [false,false,true,false,false,false,true]);
});
test("invalid inputs do not corrupt time",()=>{
  const t=new Transport(1);
  assert.throws(()=>t.seek(NaN));assert.throws(()=>new Transport(0));
  t.play();t.tick(Infinity);assert.equal(t.phase,0);
});
