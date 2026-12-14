// Classic script for offline previews, or require() for Node tests.
(function (root) {
  "use strict";
  const assets = new Map();
  function register(job) {
    const base = new URL(".", document.currentScript.src).href;
    assets.set(base, job);
  }
  function lookup(path) {
    const url = new URL(path, document.baseURI).href;
    const job = assets.get(url);
    if (!job) throw Error("Load manifest.js first for " + url);
    return job;
  }
  function facing(degrees, count) {
    return ((Math.round(degrees * count / 360) % count) + count) % count;
  }
  // Orthographic screen displacement in pixels -> ground displacement in world units.
  // Input already in world space should use pitch 90 and scale 1.
  function groundStep(dx, dy, pitch, pixelsPerUnit, count, previous = null, margin = .12) {
    if (![dx,dy,pitch,pixelsPerUnit,margin].every(Number.isFinite) || pitch < 0 || pitch > 90 ||
        pixelsPerUnit <= 0 || !Number.isInteger(count) || count < 1 || margin < 0 || margin >= .5 ||
        (previous !== null && (!Number.isInteger(previous) || previous < 0 || previous >= count)))
      throw RangeError("Invalid projection or heading");
    const ratio = Math.sin(pitch * Math.PI / 180);
    if (!ratio && dy) throw RangeError("Side view has no observable depth. Use world coordinates.");
    const x=dx/pixelsPerUnit, y=dy ? dy/ratio/pixelsPerUnit : 0;
    const distance=Math.hypot(x,y);
    const angle=Math.atan2(x,y);
    const sector=2*Math.PI/count;
    let heading=previous ?? 0;
    if (distance && count>1) {
      const gap=angle-heading*sector;
      if (previous===null || Math.abs(Math.atan2(Math.sin(gap),Math.cos(gap))) > sector*(.5+margin))
        heading=facing(angle*180/Math.PI,count);
    }
    return {heading,degrees:360*heading/count,distance,ratio};
  }
  function frameAt(clip, seconds, reduced = false) {
    const u = Math.max(0, seconds) / clip.seconds;
    const phase = reduced ? (clip.still ?? (clip.loop ? 0 : 1)) : clip.loop ? u % 1 : Math.min(1, u);
    if (clip.endpointTiming && !clip.loop) return Math.round(phase*(clip.count-1));
    return Math.min(clip.count - 1, Math.floor(phase * clip.count + 1e-8));
  }
  function rect(job, name, index) {
    const clip = job.clips[name], pitch = job.size + 2 * job.pad;
    if (!Number.isInteger(index) || index < 0 || index >= clip.count) throw RangeError("Frame");
    return [index % clip.cols * pitch + job.pad, Math.floor(index / clip.cols) * pitch + job.pad,
            job.size, job.size];
  }
  // Both formats use south as zero. bake25d can crop each clip and split one row across pages.
  function fromBake25d(pack) {
    if (pack?.format!=="bake25d" || pack.version!==1 || !["heading","clip"].includes(pack.split) ||
        ![1,4,8,16].includes(pack.headings?.count) || pack.headings.rows.length!==pack.headings.count ||
        !(pack.px>0 && pack.height>0)) throw Error("Invalid bake25d v1 pack");
    const clips=Object.create(null);
    for (const [name,c] of Object.entries(pack.clips)) {
      if (![c.frames,c.cols,c.perPage,...c.cell].every(n=>Number.isInteger(n) && n>0) ||
          c.cell.length!==2 || !(c.seconds>0) || !c.anchor.every(Number.isFinite) ||
          c.anchor.length!==2 || !c.pages.every(p=>/^[\w.-]+\.(webp|png)$/i.test(p.file)))
        throw Error("Invalid bake25d clip: "+name);
      clips[name]={...c,count:c.frames,endpointTiming:true};
    }
    return {version:1,directions:pack.headings.count, size:pack.px, span:pack.height,
            pitch:pack.camera.elevation, layout:pack.split, rows:pack.headings.rows, clips};
  }
  function sample(job,name,index,heading) {
    const c=job.clips[name];
    if (!Number.isInteger(heading) || heading<0 || heading>=job.directions ||
        !Number.isInteger(index) || index<0 || index>=c.count) throw RangeError("Unknown cell");
    if (!job.layout) return {file:name+"-"+heading+".webp",rect:rect(job,name,index),
                             anchor:job.anchor,flip:false,row:heading};
    const [row,flip]=job.rows[heading], [w,h]=c.cell;
    if (!Number.isInteger(row) || row<0 || row>=job.directions || typeof flip!=="boolean")
      throw Error("Invalid heading mapping");
    const separate=job.layout==="heading";
    const offset=(separate ? 0 : row*c.count)+index;
    const page=(separate ? row*Math.ceil(c.count/c.perPage) : 0)+Math.floor(offset/c.perPage);
    const slot=offset%c.perPage, x=slot%c.cols*w, y=Math.floor(slot/c.cols)*h;
    const sheet=c.pages[page];
    if (!sheet || x+w>sheet.w || y+h>sheet.h) throw RangeError("Frame outside sprite sheet");
    return {file:sheet.file,rect:[x,y,w,h],anchor:[c.anchor[0]/w,c.anchor[1]/h],flip,row};
  }
  // Cue positions use clip phase. Include the starting instant on the first advance only.
  function cues(clip, before, after, first) {
    if (!clip.events?.length || after<=before) return [];
    const result=[];
    const end=clip.loop ? after : Math.min(after,clip.seconds);
    const turns=Math.floor(end/clip.seconds);
    if (turns>1024) throw RangeError("Seek directly for long gaps");
    for (let k=0;k<=turns;k++) {
      if (k && !clip.loop) break;
      for (const event of clip.events) {
        const time=(k+event.at)*clip.seconds;
        if ((time>before || (first && before===0 && time===0)) && time<=end)
          result.push({...event,time,frame:frameAt(clip,event.at*clip.seconds)});
      }
    }
    return result.sort((a,b)=>a.time-b.time);
  }
  class Actor {
    constructor(job, base, initial, limit = 3) {
      if (job.format==="bake25d") job=fromBake25d(job);
      if (job.version !== 1 || !Number.isInteger(limit) || limit < 1) throw Error("Version or cache size");
      this.job = job;
      this.base = base;
      this.limit = limit;
      this.pages = new Map();
      this.state = initial;
      this.play(initial);
    }
    play(name, next = null) {
      if (!Object.hasOwn(this.job.clips, name) || (next && !Object.hasOwn(this.job.clips, next)))
        throw Error("Unknown clip");
      this.name = name;
      this.next = next;
      this.time = 0;
      this.done = false;
      this.priority = null;
      this.first = true;
    }
    setState(name) {
      if (!Object.hasOwn(this.job.clips,name) || !this.job.clips[name].loop)
        throw Error("State requires a loop");
      this.state=name;
      if (this.priority===null && this.name!==name) this.play(name);
    }
    trigger(name,priority=0) {
      if (!Object.hasOwn(this.job.clips,name) || this.job.clips[name].loop || !Number.isFinite(priority))
        throw Error("Trigger requires a one-shot and numeric priority");
      if (this.priority!==null && priority<this.priority) return false;
      this.play(name);
      this.priority=priority;
      return true;
    }
    get clip() { return this.job.clips[this.name]; }
    advance(dt, {paused = false, reduced = false, distance, catchUp = false} = {}) {
      if (paused || this.done) return [];
      const clip = this.clip;
      if (reduced && clip.loop) return [];
      const before=this.time;
      const delta=clip.stride && distance!=null ? Math.abs(distance)/clip.stride*clip.seconds :
        Math.max(0,catchUp ? dt : Math.min(.05,dt));
      if (!Number.isFinite(delta)) throw RangeError("Invalid time or distance");
      const to=reduced ? clip.seconds : before+delta;
      const events=reduced ? [] : cues(clip,before,to,this.first).map(e=>({...e,clip:this.name}));
      if (to>before) this.first=false;
      this.time=to;
      if (this.time >= clip.seconds) {
        if (clip.loop) this.time %= clip.seconds;
        else if (this.priority!==null) this.play(this.state);
        else if (this.next) this.play(this.next);
        else { this.time = clip.seconds; this.done = true; }
      }
      return events;
    }
    sample(degrees, reduced=false) {
      return sample(this.job,this.name,frameAt(this.clip,this.time,reduced),facing(degrees,this.job.directions));
    }
    marker(key,degrees,width,event=null) {
      const name=event?.clip ?? this.name;
      const c=this.job.clips[name], frame=event?.frame ?? frameAt(c,this.time);
      const s=sample(this.job,name,frame,facing(degrees,this.job.directions));
      const pt=c.markers?.[key]?.[s.row]?.[frame];
      if (!pt) return null;
      const k=width/this.job.size;
      return {x:(pt[0]-s.anchor[0]*s.rect[2])*k*(s.flip?-1:1),y:(pt[1]-s.anchor[1]*s.rect[3])*k};
    }
    page(degrees,reduced=false) {
      const {file}=this.sample(degrees,reduced);
      let im = this.pages.get(file);
      if (!im) {
        im = new Image();
        im.src = this.base + file;
      }
      this.pages.delete(file);
      this.pages.set(file, im);
      if (this.pages.size > this.limit) this.pages.delete(this.pages.keys().next().value);
      return im;
    }
    draw(ctx, x, y, width, degrees, reduced = false) {
      const image = this.page(degrees,reduced);
      if (!image.complete || !image.naturalWidth) return image.complete ? "error" : "loading";
      const s=this.sample(degrees,reduced), [ax,ay]=s.anchor;
      const w=s.rect[2]*width/this.job.size, h=s.rect[3]*width/this.job.size;
      if (s.flip) {ctx.save();ctx.translate(x,y);ctx.scale(-1,1);x=y=0;}
      ctx.drawImage(image,...s.rect,x-ax*w,y-ay*h,w,h);
      if (s.flip) ctx.restore();
      return "ready";
    }
  }
  const api = {register, lookup, facing, groundStep, frameAt, rect, fromBake25d, sample, Actor};
  if (typeof module !== "undefined") module.exports = api;
  else root.Turntable = api;
})(globalThis);
