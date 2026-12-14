"use strict";
const $ = id => document.getElementById(id);
const scene = $("world").getContext("2d"), strip = $("strip").getContext("2d");
const motion = matchMedia("(prefers-reduced-motion: reduce)");
let paused = motion.matches, tier = "medium", degrees = 45, signalOrigin = 984;
let hero, beacon, lit = false, pointer = 0, pan = 0, travel = 0, last = 0;
let lastPaint = "";
const paint = landscape(scene);
function make(kind, clip) {
  const base = "media/"+tier+"/"+kind+"/";
  return new Turntable.Actor(Turntable.lookup(base),base,clip);
}
function choose(next) {
  tier = next;
  const prev = hero;
  hero = make("courier", prev?.name || "idle");
  if (prev) {hero.time=prev.time; hero.next=prev.next;}
  beacon = make("signal",lit?"on":"off");
  const job = hero.job;
  $("heading").max = job.directions-1;
  $("heading").value = Turntable.facing(degrees,job.directions);
  turn();
  $("budget").textContent = job.snapshots+" courier frames · "+(job.bytes/1048576).toFixed(2)+" MiB WebP · "+
    (job.largest/1048576).toFixed(2)+" MiB largest decoded sheet";
  mark("tiers",tier);
}
function turn() {
  degrees = +$("heading").value*360/hero.job.directions;
  $("angle").value = degrees+"°";
}
function mark(group, current) {
  for(const button of $(group).children)
    button.setAttribute("aria-pressed",button.textContent.toLowerCase()===current);
}
function pause(value) {
  paused = value;
  $("pause").textContent = paused?"Play":"Pause";
}
$("heading").oninput = turn;
$("pause").onclick = () => pause(!paused);
for (const b of $("tiers").children) b.onclick = () => choose(b.textContent.toLowerCase());
for (const b of $("actions").children) b.onclick = () => {
  const name = b.textContent.toLowerCase();
  hero.play(name,name==="wave"?"idle":null);
  if (motion.matches && paused) hero.time = (hero.clip.still || 0)*hero.clip.seconds;
  else pause(false);
};
$("trigger").onclick = () => {
  lit = !lit;
  if (lit && !(motion.matches && paused)) {beacon.play("activate","on"); pause(false);}
  else beacon.play(lit?"on":"off");
  $("trigger").setAttribute("aria-pressed",lit);
  $("trigger").textContent = lit?"Reset beacon":"Light beacon";
  const pos = signalX(travel + pan);
  if(pos < 110 || pos > 1330 || Math.abs(pos-(641-pan)) < 185) signalOrigin = travel+984;
};
function signalX(camera) { return ((signalOrigin-camera+120)%1440+1440)%1440-120; }
$("world").onclick = e => {
  const x = e.offsetX*1440/$("world").clientWidth, y=e.offsetY*600/$("world").clientHeight;
  if(Math.abs(x-signalX(travel+pan)) < 78 && y>310 && y<500) $("trigger").click();
};
$("world").onpointermove = e => pointer = 120*(e.offsetX/$("world").clientWidth-.5);
$("world").onpointerleave = () => pointer = 0;
$("strip").onclick = e => {
  pause(true);
  const c=hero.clip, index=Math.min(c.count-1,Math.floor(e.offsetX/$("strip").clientWidth*c.count));
  hero.time = (index+.5)*c.seconds/c.count;
};
motion.onchange = () => {if(motion.matches) pause(true);};
function shadow(x,y,r) {
  scene.fillStyle="#492c3880"; scene.beginPath();
  scene.ellipse(x,y,r,r*.18,0,0,Math.PI*2); scene.fill();
}
function film() {
  const c=hero.clip, job=hero.job, im=hero.page(degrees);
  const i=Turntable.frameAt(c,hero.time);
  const width=1440/c.count, edge=Math.min(width,120);
  strip.clearRect(0,0,1440,120);
  for(let k=0;k<c.count;k++){
    strip.fillStyle=k===i?"#5c4d2e":"#202e3d";
    strip.fillRect(k*width+2,0,width-4,120);
    if(k===i) {strip.fillStyle="#ffcc5e"; strip.fillRect(k*width+2,116,width-4,4);}
    if(im.complete && im.naturalWidth) strip.drawImage(im,...Turntable.rect(job,hero.name,k),
      (k+.5)*width-edge/2,60-edge/2,edge,edge);
  }
  $("clip").textContent = hero.name+"  /  "+(i+1)+" of "+c.count;
  $("info").textContent = job.directions+" views · "+job.size+" px · "+c.count+" frames";
}
function tick(now) {
  const dt = Math.min(.05,(now-last)/1000);
  last = now;
  const distance = !paused && hero.name==="walk" ? dt*hero.clip.stride/hero.clip.seconds : 0;
  hero.advance(dt,{paused,distance}); beacon.advance(dt,{paused});
  if (!paused) {
    pan += (pointer-pan)*Math.min(1,dt*6);
    travel += distance*315/hero.job.span*Math.sin(degrees*Math.PI/180);
  }
  const camera = travel+pan;
  // Skip redundant composites and DOM writes. Image completion invalidates a paused frame.
  const key = [tier,degrees,camera,$("depth").checked,hero.name,beacon.name,
    Turntable.frameAt(hero.clip,hero.time),Turntable.frameAt(beacon.clip,beacon.time),
    hero.page(degrees).complete,beacon.page(0).complete].join("/");
  if(key === lastPaint) { requestAnimationFrame(tick); return; }
  lastPaint = key;
  paint(camera,$("depth").checked);
  const bx = signalX(camera);
  const hx = 641-pan;
  shadow(bx,483,68); shadow(hx,492,77);
  if(beacon.name==="on"){
    const g=scene.createRadialGradient(bx,365,2,bx,365,130);
    g.addColorStop(0,"#89ffe8c9");g.addColorStop(1,"#89ffe800");
    scene.fillStyle=g;scene.fillRect(bx-130,235,260,260);
  }
  const prop = beacon.draw(scene,bx,483,225,0);
  const actor = hero.draw(scene,hx,492,315,degrees);
  $("status").textContent = [actor,prop].includes("error")?"Missing sheet. Check media files.":"";
  paint(camera,$("depth").checked,true);
  mark("actions",hero.name);
  film();
  requestAnimationFrame(tick);
}
choose(tier); pause(paused); requestAnimationFrame(tick);
