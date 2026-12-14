const test=require("node:test");
const assert=require("node:assert/strict");
const path=require("node:path"), fs=require("node:fs");
const {Actor,groundStep,sample,frameAt,fromBake25d}=require("../plugins/turntable/skills/bake-25d/scripts/player.js");
const {describe,exportAtlas}=require("../plugins/turntable/skills/bake-25d/scripts/atlas.cjs");
const courier=require("../demo/media/medium/courier/manifest.json");

function pack(split="clip"){
  return {format:"bake25d",version:1,height:2,px:100,camera:{elevation:30},split,
    headings:{count:4,rows:[[0,false],[1,false],[2,false],[1,true]]},
    clips:{wave:{seconds:1,loop:false,frames:3,cell:[60,90],anchor:[20,80],cols:2,perPage:2,
      pages:Array.from({length:split==="clip"?5:6},(_,i)=>({file:"page"+i+".webp",w:120,h:90})),
      markers:{hand:[[],[[12,21],[14,20],[10,10]],[]]},events:[{name:"greet",at:.26}]}}};
}
test("a pitched floor preserves distance and heading, including wraparound",()=>{
  const move=groundStep(100,50,30,100,8);
  assert.ok(Math.abs(move.distance-Math.SQRT2)<1e-8);
  assert.equal(move.heading,1);
  assert.equal(groundStep(0,0,30,100,8,7).heading,7);
  assert.equal(groundStep(-.47,1,90,1,8,0).heading,0);
  assert.equal(groundStep(-.65,1,90,1,8,0).heading,7);
  assert.equal(groundStep(1,0,0,100,8).heading,2);
  assert.throws(()=>groundStep(0,1,0,100,8));
});
test("cropped clips, mirrored markers and partial heading pages",()=>{
  for(const split of ["clip","heading"]){
    const a=new Actor(pack(split),"","wave");
    const e=a.advance(.8,{catchUp:true});
    assert.equal(e.length,1);assert.equal(e[0].frame,1);
    assert.deepEqual(a.marker("hand",270,100,e[0]),{x:6,y:-60});
    assert.equal(a.marker("missing",270,100),null);
    const s=sample(a.job,"wave",2,3);
    assert.equal(s.file,split==="clip"?"page2.webp":"page3.webp");
    assert.equal(s.flip,true);
    assert.deepEqual(s.rect,split==="clip"?[60,0,60,90]:[0,0,60,90]);
    assert.equal(frameAt(a.clip,.26),1);
    assert.equal(describe(pack(split)).stats.snapshots,9);
    assert.equal(describe(pack(split)).stats.displayed,12);
  }
});
test("events do not repeat at a boundary or run while paused",()=>{
  const a=new Actor(courier,"","walk");
  assert.deepEqual(a.advance(0,{distance:0}),[]);
  assert.deepEqual(a.advance(.1,{distance:.88}).map(e=>e.frame),[0,6]);
  assert.deepEqual(a.advance(.1,{distance:.88,paused:true}),[]);
  assert.deepEqual(a.advance(.1,{distance:.88}).map(e=>e.frame),[0]);
  assert.deepEqual(a.advance(2,{catchUp:true}).map(e=>e.frame),[6,0,6,0]);
});
test("return to current state, priority, cancellation and reduced motion",()=>{
  const a=new Actor(courier,"","idle");
  a.trigger("wave",2);a.setState("walk");
  assert.equal(a.trigger("wave",1),false);
  assert.equal(a.advance(.2,{catchUp:true}).length,0);
  a.trigger("wave",3);
  assert.deepEqual(a.advance(.4,{catchUp:true}),[]);
  const events=a.advance(.6,{catchUp:true});
  assert.equal(events[0].name,"hello");
  assert.equal(events[0].frame,6);
  assert.equal(a.name,"walk");
  a.trigger("wave");assert.deepEqual(a.advance(0,{reduced:true}),[]);
  assert.equal(a.name,"walk");
});
test("export checks budget, hashes and page paths before writing",()=>{
  const src=path.join(__dirname,"../demo/media/medium/courier/manifest.json");
  assert.throws(()=>describe(courier,35),/budget/);
  const mac=pack();mac.clips.wave.pages[0].file="../bad.png";
  assert.throws(()=>fromBake25d(mac));
  const {pages,stats}=describe(courier,36);
  assert.equal(stats.decoded,courier.decoded);
  assert.deepEqual(pages.get("walk-2.webp").data.frames["walk/2/0011"].frame,{x:982,y:198,w:192,h:192});
  const tmp=fs.mkdtempSync(path.join(require("node:os").tmpdir(),"turntable-"));
  const file=path.join(tmp,"manifest.json");
  try{
    fs.copyFileSync(src,file);
    fs.writeFileSync(path.join(tmp,"walk-0.webp"),"wrong image");
    assert.throws(()=>exportAtlas(file,path.join(tmp,"dest")),/checksum/);
    assert.ok(!fs.existsSync(path.join(tmp,"dest")));
  }finally{
    fs.unlinkSync(file);fs.unlinkSync(path.join(tmp,"walk-0.webp"));fs.rmdirSync(tmp);
  }
});
