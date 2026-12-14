// Optional integration test. Set PIXI_JS to the local path of PixiJS v8's pixi.min.js.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {describe}=require("../plugins/turntable/skills/bake-25d/scripts/atlas.cjs");
const job=require("../demo/media/medium/courier/manifest.json");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME||undefined});
  try {
    const page=await browser.newPage();
    const routes={
      "/pixi.js":process.env.PIXI_JS,
      "/frames.js":"plugins/turntable/skills/integrate-25d/scripts/pixi-frames.js",
      "/walk.webp":"demo/media/medium/courier/walk-2.webp"
    };
    await page.route("**/*",route=>{
      const key=new URL(route.request().url()).pathname;
      if(key==="/")return route.fulfill({contentType:"text/html",body:"<body></body>"});
      if(!routes[key])return route.abort();
      return route.fulfill({path:path.resolve(routes[key])});
    });
    await page.goto("https://test.invalid/");
    await page.addScriptTag({url:"/pixi.js"});
    await page.addScriptTag({url:"/frames.js"});
    const report=await page.evaluate(async ({job,atlas})=>{
      const app=new PIXI.Application();
      await app.init({width:256,height:256,preference:"webgl",autoStart:false,backgroundAlpha:0});
      const page=await PIXI.Assets.load("/walk.webp");
      const cells=TurntablePixiFrames(PIXI,page,job,"walk");
      const sheet=new PIXI.Spritesheet(page,atlas);
      await sheet.parse();
      const imported=sheet.animations["walk/2"];
      if(imported.length!==cells.length)throw Error("Atlas frame count mismatch");
      const sprite=new PIXI.Sprite(cells[0]);
      sprite.anchor.set(...job.anchor);
      sprite.position.set(128,200);
      app.stage.addChild(sprite);
      function render(i){
        sprite.texture=cells[i];
        app.render();
        // Check the actual canvas framebuffer immediately after the stage render.
        const gl=app.renderer.gl, px=new Uint8Array(256*256*4);
        gl.readPixels(0,0,256,256,gl.RGBA,gl.UNSIGNED_BYTE,px);
        if(gl.getError()!==gl.NO_ERROR)throw Error("Framebuffer read failed");
        let sum=0;
        for(let j=3;j<px.length;j+=4)sum+=px[j];
        return sum;
      }
      const result=[PIXI.VERSION,app.renderer.gl.getParameter(app.renderer.gl.VERSION),
                    cells.length,...cells.map((_,i)=>render(i))];
      for (let i=0;i<cells.length;i++) {
        cells[i].destroy(false);
        cells[i]=imported[i];
        if (render(i)!==result[3+i])throw Error("Imported frame differs at "+i);
      }
      app.destroy(true,{children:true});
      sheet.destroy(false);
      await PIXI.Assets.unload("/walk.webp");
      return result;
    },{job,atlas:describe(job).pages.get("walk-2.webp").data});
    console.log(report);
    assert.equal(report[2],12);
    assert.ok(report.slice(3).every(n=>n>0));
    assert.ok(new Set(report.slice(3)).size>1);
  } finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
