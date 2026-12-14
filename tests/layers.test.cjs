const test = require("node:test");
const assert = require("node:assert/strict");
const {offset,origins} = require("../plugins/turntable/skills/parallax-25d/scripts/layers.js");
test("positive and negative pans cover every pixel",()=>{
  for(const camera of [-4000,-341,-1,0,1,77,9000]){
    const xs=origins(camera,.77,320,1040);
    assert.ok(xs[0]<=0 && xs.at(-1)+320>=1040);
    for(let i=1;i<xs.length;i++) assert.equal(xs[i]-xs[i-1],320);
  }
});
test("depth off tracks the contact plane",()=>{
  assert.equal(offset(100,.1,500),-10);
  assert.equal(offset(100,.1,500,false),-100);
  assert.equal(offset(100,1,500),-100);
  assert.throws(()=>origins(10,.2,0,400));
});
