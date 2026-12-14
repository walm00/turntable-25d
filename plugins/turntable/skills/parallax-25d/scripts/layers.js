// Pure camera geometry. Inputs and outputs are logical pixels.
(function(root) {
  function offset(camera, factor, tile, depth = true) {
    if (![camera,factor,tile].every(Number.isFinite) || tile <= 0) throw RangeError("Invalid layer");
    return Math.round(-camera * (depth ? factor : 1)) % tile || 0;
  }
  function origins(camera, factor, tile, viewport, depth = true) {
    const start = offset(camera,factor,tile,depth);
    if (!Number.isFinite(viewport) || viewport <= 0) throw RangeError("Invalid viewport");
    const xs = [];
    for(let x=start>0?start-tile:start;x<viewport;x+=tile) xs.push(x);
    return xs;
  }
  const api = {offset,origins};
  if(typeof module !== "undefined") module.exports=api;
  else root.TurntableLayers=api;
})(globalThis);
