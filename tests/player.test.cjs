const {test} = require("node:test");
const assert = require("node:assert/strict");
const {Actor,frameAt,facing,rect} = require("../plugins/turntable/skills/bake-25d/scripts/player.js");
const job = require("../demo/media/medium/courier/manifest.json");
const make = () => new Actor(job,"","walk");
test("direction wraps either way",()=>{
  assert.deepEqual([-45,0,45,91,359,360].map(a=>facing(a,8)),[7,0,1,2,0,0]);
});
test("loop and one-shot use different endpoints",()=>{
  assert.equal(frameAt(job.clips.wave,1),11);
  assert.equal(frameAt(job.clips.walk,1),0);
  assert.equal(frameAt(job.clips.wave,0,true),5);
  assert.equal(frameAt({count:9,seconds:.75,loop:false},.75,true),8);
  assert.deepEqual(rect(job,"walk",11),[982,198,192,192]);
  assert.throws(()=>rect(job,"walk",12));
});
test("advance gait only by distance when supplied",()=>{
  const actor = make();
  actor.advance(10,{distance:0}); assert.equal(actor.time,0);
  actor.advance(0,{distance:.88}); assert.equal(actor.time,.5);
  actor.advance(1,{paused:true}); assert.equal(actor.time,.5);
  actor.advance(10); assert.equal(actor.time,.55);
});
test("finish once, return to idle, allow deliberate retrigger",()=>{
  const actor = make();
  actor.play("wave","idle");
  for(let n=0;n<21;n++) actor.advance(.05);
  assert.equal(actor.name,"idle");
  actor.play("wave");
  actor.advance(.01,{reduced:true}); assert.equal(actor.done,true);
  actor.play("wave","idle"); actor.advance(0,{reduced:true}); assert.equal(actor.name,"idle");
  assert.throws(()=>actor.play("not-a-clip"));
});
test("LRU limits live references, handles failed sheets",()=>{
  global.Image=class {complete=true; naturalWidth=0};
  const actor=make();
  for(let i=0;i<8;i++) actor.page(i*45);
  assert.equal(actor.pages.size,3);
  assert.equal(actor.draw(null,0,0,1,0),"error");
});
