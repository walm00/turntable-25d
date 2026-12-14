"use strict";
const $ = id => document.getElementById(id);
const scene = $("world").getContext("2d"), paint = landscape(scene);
const media = matchMedia("(prefers-reduced-motion: reduce)");
const {Transport,Entry,mountLoop} = TurntableHost;
function actor(kind, clip) {
  const base="media/medium/"+kind+"/";
  return new Turntable.Actor(Turntable.lookup(base),base,clip);
}
const hero=actor("courier","idle"), beacon=actor("signal","off"), model=actor("courier","walk");
const timeline=new Transport(model.clip.seconds,()=>{$("note").textContent="Cycle complete";});
timeline.speed=Number($("rate").value);
const start=300, target=1240, edge=target-156, size=302;
let app, paused, facing, x, lit, zone, cache="", feedback="";
const pressed=new Map();
const keys={ArrowLeft:-1,ArrowRight:1,KeyA:-1,KeyD:1};
function release() {
  pressed.clear();
  for(const b of $("direction").children)b.classList.remove("active");
}
function setPause(next) {
  paused=next;
  release();
  $("pause").textContent=paused?"Resume":"Pause";
}
function reset() {
  x=start; facing=45; lit=false; feedback="";
  zone=new Entry(x>=edge);
  hero.play("idle"); hero.setState("idle"); beacon.play("off"); setPause(false);
  cache="";
}
function mode(isApp) {
  app=isApp; release(); timeline.pause(); cache="";
  $("app").hidden=!app; $("game").hidden=app;
  $("gameMode").setAttribute("aria-pressed",!app);
  $("appMode").setAttribute("aria-pressed",app);
  $("title").textContent=app?"App  /  Walk cycle":"Game  /  Signal Ridge";
  $("note").textContent=app?"Choose a view and press play.":"";
}
function wave() {
  if(app || paused || hero.name==="wave" || pressed.size) return;
  facing=0;
  hero.trigger("wave");
  feedback="Waving…";
}
$("gameMode").onclick=()=>mode(false);
$("appMode").onclick=()=>mode(true);
$("reset").onclick=reset;
$("pause").onclick=()=>setPause(!paused);
$("wave").onclick=wave;
const listeners=new AbortController(), options={signal:listeners.signal};
window.addEventListener("keydown",event=>{
  if(app || paused || event.metaKey || event.ctrlKey || event.altKey) return;
  if(Object.hasOwn(keys,event.code)) {
    event.preventDefault();
    pressed.set(event.code,keys[event.code]);
  } else if(event.code==="Space" && event.target.tagName!=="BUTTON") {
    event.preventDefault();
    if(!event.repeat) wave();
  }
},options);
window.addEventListener("keyup",event=>pressed.delete(event.code),options);
for(const [id,direction] of [["left",-1],["right",1]]) {
  const button=$(id);
  button.onpointerdown=e=>{
    if(paused || app || e.button!==0) return;
    button.setPointerCapture(e.pointerId);
    pressed.set(e.pointerId,direction);
  };
  button.onpointerup=button.onpointercancel=button.onlostpointercapture=e=>pressed.delete(e.pointerId);
  // Keyboard activation of a focused direction button moves one short step.
  button.onclick=e=>{ if(e.detail===0 && !paused && !app) move(direction,36); };
}
$("seek").oninput=()=>{
  timeline.pause();
  timeline.seek(Number($("seek").value)/1000);
  $("note").textContent="Inspecting a pose";
};
$("rate").onchange=()=>{timeline.speed=Number($("rate").value);};
$("play").onclick=()=>{
  if(timeline.playing) timeline.pause(); else timeline.play();
  $("note").textContent=timeline.playing?"Playing one cycle":"Paused";
};
$("replay").onclick=()=>{timeline.replay();$("note").textContent="Playing one cycle";};
function move(axis,amount) {
  const old=x;
  x=Math.max(130, Math.min(edge,x+axis*amount));
  const dx=x-old;
  if(dx) {
    facing=dx>0?90:270;
    if(hero.priority!==null)hero.play("walk"); // Steering cancels a greeting.
    hero.setState("walk");
    feedback="";
  } else hero.setState("idle");
  if(zone.update(x>=edge) && !lit) {
    // The host commits quest progress even if the animation is skipped or missing.
    lit=true;
    beacon.play("activate","on");
    facing=0;
    hero.setState("idle");
    hero.trigger("wave",1);
  }
  return Turntable.groundStep(dx,0,hero.job.pitch,size/hero.job.span,hero.job.directions).distance;
}
function updateGame(elapsed) {
  const dt=Math.min(.05,elapsed);
  const input=new Set(pressed.values());
  const axis=Number(input.has(1))-Number(input.has(-1));
  const distance=paused?0:move(axis,dt*264);
  const cues=hero.advance(dt,{paused,distance,reduced:media.matches});
  if(cues.some(e=>e.name==="hello") || (media.matches && feedback==="Waving…"))
    feedback="The courier waved.";
  beacon.advance(dt,{paused,reduced:media.matches});
  $("left").classList.toggle("active",axis<0);
  $("right").classList.toggle("active",axis>0);
  const message=paused?"Paused":lit?"Beacon lit. Route complete.":feedback||"Move right to light the beacon.";
  if($("note").textContent!==message)$("note").textContent=message;
  $("readout").textContent=lit?"1 / 1 beacon":Math.round(edge-x)+" px to go";
  $("progress").firstElementChild.style.width=Math.max(0,(x-start)/(edge-start)*100)+"%";
}
function updateApp(dt) {
  timeline.tick(dt);
  // The host plays one cycle of a looping source and holds the last cell.
  const index=timeline.index(model.clip.count);
  model.time=(index+.5)*model.clip.seconds/model.clip.count;
  $("seek").value=String(Math.round(1000*timeline.phase));
  $("cursor").textContent="Frame "+(index+1)+" / "+model.clip.count;
  $("play").textContent=timeline.playing?"Pause":"Play";
}
function shade(px,py,w) {
  scene.fillStyle="#3c223577";scene.beginPath();
  scene.ellipse(px,py,w,Math.sin(hero.job.pitch*Math.PI/180)*w,0,0,Math.PI*2);scene.fill();
}
function draw(dt) {
  if(app) updateApp(dt); else updateGame(dt);
  const subject=app?model:hero;
  const angle=app?Number($("view").value):facing;
  const camera=app||media.matches?0:Math.max(0,x-535);
  const key=[app,subject.name,subject.time,angle,subject.page(angle).complete,
    app?0:x,beacon.name,beacon.time,beacon.page(0).complete,media.matches].join("/");
  if(key===cache)return;
  cache=key;
  paint(camera,!media.matches);
  const sx=app?720:x-camera;
  let prop="ready";
  if(!app) {
    const bx=target-camera;
    shade(bx,484,70);
    prop=beacon.draw(scene,bx,484,220,0,media.matches);
  }
  shade(sx,494,app?111:76);
  const result=subject.draw(scene,sx,494,app?483:size,angle,!app && media.matches);
  if(result!=="ready") {
    scene.fillStyle="#233346";
    scene.beginPath();scene.arc(sx,466,23,0,Math.PI*2);scene.fill();
  }
  $("status").textContent=[result,prop].includes("error")?"Missing image. Controls remain available.":"";
  paint(camera,!media.matches,true);
}
function suspend(){release();timeline.pause();}
reset(); mode(location.hash==="#app");
let stop=mountLoop(draw,suspend);
window.addEventListener("pagehide",e=>{
  stop();
  if(!e.persisted)listeners.abort();
});
window.addEventListener("pageshow",e=>{if(e.persisted)stop=mountLoop(draw,suspend);});
media.addEventListener("change",()=>{if(media.matches) suspend();},options);
