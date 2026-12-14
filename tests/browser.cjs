// Optional smoke test and README capture. Requires Playwright with Chromium.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined });
  try {
    const page = await browser.newPage({ viewport: { width: 1200, height: 900 } });
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("requestfailed", r => errors.push(r.url()));
    await page.goto(pathToFileURL(path.resolve("demo/index.html")).href);
    const click = name => page.getByRole("button",{name,exact:true}).click();
    const ready = () => page.waitForFunction(()=>hero.page(degrees).naturalWidth && beacon.page(0).naturalWidth);
    await ready();
    await click("Walk");
    for(const [tier,count] of [["Minimum",4],["Medium",8],["Best",16]]) {
      await click(tier);
      assert.equal(await page.evaluate(()=>hero.job.directions),count);
      for(let d=0;d<count;d++){
        await page.locator("#heading").fill(String(d));
        await ready();
      }
    }
    await page.locator("#heading").fill("2");
    await click("Idle");
    await click("Light beacon");
    await page.waitForFunction(()=>beacon.name==="on");
    await ready();
    await click("Wave");
    await page.waitForFunction(()=>hero.name==="wave" && hero.time>.33);
    await click("Pause");
    await ready();
    fs.mkdirSync("work",{recursive:true});
    await page.screenshot({path:"work/desktop.png",fullPage:true});
    await page.locator("#strip").click({position:{x:4,y:10}});
    await page.waitForFunction(()=>paused && hero.time < .05);
    await click("Play");
    await page.waitForFunction(()=>hero.name==="idle");
    await click("Reset beacon");
    assert.equal(await page.evaluate(()=>beacon.name),"off");
    await page.locator("#depth").uncheck();
    await page.emulateMedia({reducedMotion:"reduce"});
    await page.waitForFunction(()=>paused);
    await click("Light beacon");
    assert.equal(await page.evaluate(()=>beacon.name),"on");
    await page.setViewportSize({width:375,height:720});
    await page.screenshot({path:"work/phone.png",fullPage:true});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=375));
    if(process.env.SHORTLIST) {
      await page.goto(pathToFileURL(path.resolve(process.env.SHORTLIST)).href);
      assert.equal(await page.locator("article:visible").count(),2);
      await page.locator("input").fill("wave hand");
      assert.equal(await page.locator("article:visible").count(),1);
      assert.equal(await page.locator("article:visible h2").textContent(),"Wave One Hand");
      assert.equal(await page.locator("img").count(),0);
    }
    assert.deepEqual(errors,[]);
    console.log("Passed all 28 headings, tiers, wave, beacon, pause, scrub, parallax control and narrow layout");
  } finally { await browser.close(); }
})().catch(err=>{console.error(err); process.exitCode=1;});
