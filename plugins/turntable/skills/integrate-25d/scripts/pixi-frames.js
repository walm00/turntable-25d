// PixiJS v8. All frames share one page source. Cache this result per loaded page.
(function(root) {
  "use strict";
  function frames(PIXI, page, job, name) {
    const c = job.clips[name], edge = job.size + 2 * job.pad;
    if (job.version !== 1 || !c || page.width !== edge*c.cols ||
        page.height !== edge*c.rows || c.count > c.cols*c.rows) {
      throw Error("Unexpected page dimensions or manifest. Load a full, unscaled page.");
    }
    return Array.from({length:c.count}, (_,i) => new PIXI.Texture({
      source:page.source,
      frame:new PIXI.Rectangle(i%c.cols*edge+job.pad,Math.floor(i/c.cols)*edge+job.pad,
                              job.size,job.size)
    }));
  }
  if (typeof module !== "undefined") module.exports=frames;
  else root.TurntablePixiFrames=frames;
})(globalThis);
