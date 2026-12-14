# Bake and play

Paths below start in the skill folder. Use a Blender executable on PATH and Python with Pillow. Work on a trusted copy without lights, camera cuts, compositing effects, ground, or scenery. The bake script adds an orthographic camera and three lights, and renders transparent RGBA in Cycles. Use Z up and face −Y. Put the point between the feet at the world origin. Camera yaw zero sees the front. Positive yaw turns the projected facing toward screen right. Use source timeline frames for ranges, independent of the output sample rate.

Save a shot list as `shots.json`.

```json
{
  "pitch": 15, "center": 1.42, "span": 3.8,
  "clips": {
    "idle": {"range": [0,48], "seconds": 1, "loop": true, "rate": 0.5},
    "walk": {"range": [48,96], "seconds": 1, "loop": true, "stride": 1.76},
    "wave": {"range": [96,144], "seconds": 1, "loop": false, "still": 0.48}
  }
}
```

`pitch` is elevation in degrees. `center` is the camera target height. `span` is square orthographic width in world units. Keep all three fixed across related clips. Raise span for clipping. Override `directions` at the top level for a fixed view or a custom count. Use a separate job per pitch. Consider two overlapping pitch bands and hysteresis if your map tilts. Avoid paying for angles people never see.

```sh
python scripts/plan.py shots.json
blender -b --factory-startup --disable-autoexec actor.blend --python-exit-code 1 -P scripts/bake.py -- shots.json medium work/frames
python scripts/pack.py work/frames work/actor
```

Use new output directories. For first proof, set four directions and equal start/end frames for the largest gesture and a neutral pose. Review margins, lights, scale, drift and small details. For each tier, `minimum` uses 4 angles at 8 samples/s and 128 px, `medium` uses 8 at 12 and 192 px, `best` uses 16 at 24 and 256 px. Multiply seconds by samples/s and optional rate, round to nearest integer, minimum two for motion. A static range always yields one frame. A loop uses i/N. A one-shot uses i/(N−1). Store seconds separately so changing tiers preserves timing.

## Manifest v1

Set optional top-level `budgetMiB` in the shot list to cap all decoded sheets before rendering and packing. The planning command compares tiers, while an over-budget selected bake fails. New manifests carry a SHA-256 digest per image. See [angles and connectors](angles.md) for image verification, per-pose cues and engine exports.

The JSON is portable. The JS companion registers the same data in a classic script for local previews. The packer retains every fixed cell and puts a two-pixel transparent gutter around it. Each clip and direction has one row-major WebP page named `<clip>-<direction>.webp`. The longest side is at most 2048 px. Split long actions at meaningful poses if a page won't fit. Use separate files for close-ups and map art.

- `size` excludes padding. Source origin is `(i % cols, floor(i / cols)) * (size + 2 * pad) + pad` on each axis. Copy one size-square. Use premultiplied alpha blending where supported. Check edges against light and dark colors.
- `anchor` is the normalized screen position of the world origin inside the unpadded cell. Place the destination top left at the world point projected onto the screen minus anchor times drawn cell size. Never recenter each frame by visible pixels.
- `still` selects a normalized time for a representative static pose. `stride` is distance per complete loop. The app owns events, transitions, speed and collision. `bytes` counts WebP files. `decoded` sums width × height × 4 across padded pages. `largest` is a single page in bytes. Budget for cache size, CPU/GPU copies, layers and upload overhead separately.

## Runtime example

Load `scripts/player.js` before `actor/manifest.js` in a page containing a canvas. Place the packed pages next to the manifest. Use an app update loop or adapt this fragment.

```js
const ctx = document.querySelector("canvas").getContext("2d");
const hero = new Turntable.Actor(Turntable.lookup("actor/"), "actor/", "idle");
const motion = matchMedia("(prefers-reduced-motion: reduce)");
document.querySelector("canvas").onclick = () => hero.play("wave", "idle");
let prev = performance.now();
function draw(now) {
  const reduced = motion.matches;
  hero.advance((now-prev)/1000, {paused: document.hidden, reduced});
  prev = now;
  ctx.clearRect(0,0,ctx.canvas.width,ctx.canvas.height);
  const state = hero.draw(ctx, 120, 130, 140, 45, reduced);
  if (state !== "ready") ctx.fillText("Courier", 100, 120);
  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
```

For movement, call `play("walk")` **only on entry** and pass the world distance since the last update as `distance` in the advance options. For idle, pass elapsed seconds. The sample player caps wall-clock deltas at 50 ms. It holds up to three sheet references per actor. The browser may keep additional decoded data. Preload the likely next page or keep a poster available. A holding one-shot sets `done`. Supplying a next clip changes clips at completion. Reduced motion skips a transition to its destination. Provide an accessible text or still alternative for meaningful actions.

For a map trigger, compare the previous and current set of entered zones. Trigger only new entries, check progression, and seed the set on spawn or teleport. Store object state outside animation. Draw sky, slow hills, midground, ground, then actors sorted by projected feet, followed by foreground. Try factors 0.1 and 0.3 for hills and woods, 1 for the game plane and 1.4 for foreground. Apply the same world transform to the player, contacts, markers and hit tests. Keep HUD coordinates independent. Pause ambient motion when hidden.

**Native port.** Load JSON once. Decode just the next required page off the UI thread, retain the previous frame until ready, and reject stale loads after a state change. On Android draw a source rectangle to the anchored destination in Canvas, and tie the clock to lifecycle and visibility. For half-size decode, scale source bounds as well as gutters. If scaled edges would be fractional, supply a smaller authored tier. Profile on target hardware.
