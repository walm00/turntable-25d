// Read data only. Export each page as a TexturePacker-style JSON hash plus unchanged pixels.
"use strict";
const fs = require("node:fs"), path = require("node:path"), crypto = require("node:crypto");
const {fromBake25d, sample} = require("./player.js");

function describe(source, budgetMiB = Infinity) {
  const job = source.format==="bake25d" ? fromBake25d(source) : source;
  if (job.version!==1 || !Number.isInteger(job.directions) || job.directions<1 ||
      job.directions>64 || !(budgetMiB>0)) throw Error("Invalid manifest or memory budget");
  const pages = new Map();
  let decoded=0, largest=0, snapshots=0, displayed=0;
  for (const [name,c] of Object.entries(job.clips)) {
    if (!/^[\w-]+$/.test(name) || !Number.isInteger(c.count) || c.count<1 || c.count>4096)
      throw Error("Invalid clip");
    for (let d=0;d<job.directions;d++) {
      for (let i=0;i<c.count;i++) {
        const s=sample(job,name,i,d), [x,y,w,h]=s.rect;
        displayed++;
        if (s.flip) continue;  // A mirrored heading is an alias, not a second copy.
        if (!/^[\w-][\w.-]*\.(webp|png)$/i.test(s.file)) throw Error("Invalid image filename");
        if (!pages.has(s.file)) {
          const info=c.pages?.find(p=>p.file===s.file);
          const edge=job.size+2*job.pad;
          const size=info ? {w:info.w,h:info.h} : {w:c.cols*edge,h:c.rows*edge};
          if (![size.w,size.h].every(v=>Number.isSafeInteger(v) && v>0)) throw Error("Invalid page");
          const bytes=size.w*size.h*4;
          decoded+=bytes;
          largest=Math.max(largest,bytes);
          if (decoded>budgetMiB*2**20) throw Error("Decoded pages exceed "+budgetMiB+" MiB budget");
          pages.set(s.file,{hash:info?.sha256 ?? job.sha256?.[s.file], data:{
            frames:{},animations:{},meta:{image:s.file,format:"RGBA8888",scale:"1",size}
          }});
        }
        const {data}=pages.get(s.file);
        if (![x,y,w,h].every(Number.isSafeInteger) || x<0 || y<0 || w<1 || h<1 ||
            x+w>data.meta.size.w || y+h>data.meta.size.h) throw Error("Frame outside "+s.file);
        const run=name+"/"+d, key=run+"/"+String(i).padStart(4,"0");
        const [ax,ay]=s.anchor;
        data.frames[key]={frame:{x,y,w,h},rotated:false,trimmed:false,
          spriteSourceSize:{x:0,y:0,w,h},sourceSize:{w,h},anchor:{x:ax,y:ay}};
        (data.animations[run]??=[]).push(key);
        snapshots++;
      }
    }
  }
  if (!pages.size) throw Error("No pages");
  return {pages,stats:{snapshots,displayed,decoded,largest}};
}

function exportAtlas(file,dest,budgetMiB) {
  if (fs.existsSync(dest)) throw Error("Choose a new output directory");
  const raw=fs.readFileSync(file,"utf8");
  const {pages,stats}=describe(JSON.parse(raw),budgetMiB);
  const records=[];
  for(const [name,{hash,data}] of pages) {
    const input=path.join(path.dirname(file),name);
    if(!fs.lstatSync(input).isFile()) throw Error("Expected a regular file: "+name);
    const digest=crypto.createHash("sha256").update(fs.readFileSync(input)).digest("hex");
    if(hash && hash!==digest) throw Error("Page checksum mismatch: "+name);
    records.push({name,input,data,digest});
  }
  fs.mkdirSync(dest,{recursive:true});
  for (const {name,input,data,digest} of records) {
    const output=path.join(dest,name);
    fs.copyFileSync(input,output,fs.constants.COPYFILE_EXCL);
    if(crypto.createHash("sha256").update(fs.readFileSync(output)).digest("hex")!==digest)
      throw Error("Copy failed verification: "+name);
    fs.writeFileSync(output+".json",JSON.stringify(data)+"\n",{flag:"wx"});
  }
  fs.writeFileSync(path.join(dest,"source.json"),raw,{flag:"wx"});
  const template=fs.readFileSync(path.join(__dirname,"preview.html"),"utf8");
  fs.copyFileSync(path.join(__dirname,"player.js"),path.join(dest,"player.js"),fs.constants.COPYFILE_EXCL);
  fs.writeFileSync(path.join(dest,"preview.html"),
    template.replace("PACK_DATA",()=>raw.replaceAll("<","\\u003c")),{flag:"wx"});
  return stats;
}
if(require.main===module) {
  const [file,dest,limit]=process.argv.slice(2);
  if(!file || !dest) throw Error("Usage: node atlas.cjs MANIFEST NEW_DIRECTORY [DECODED_MiB]");
  console.log(exportAtlas(file,dest,limit===undefined?Infinity:Number(limit)));
}
module.exports={describe,exportAtlas};
