# Integrate with the host

Start at the real component, engine scene or activity. Trace one input into a state change, one frame through the existing renderer and one exit through cleanup. Use that path to add animation. Keep persistence, hit tests, navigation, scoring, exercise counts and unlocks in the domain layer.

## Write an event contract

| Actual event to locate | Guard | Visual behavior | State owner |
| --- | --- | --- | --- |
| Movement resolved | Nonzero displacement after collisions | Enter walk once, advance from distance and select heading | Simulation |
| Zone entered | Outside to inside, eligible, uncollected | Activate beacon, then hold the lit state | Quest or app state |
| Incorrect answer | New submission ID, encounter still active | Flinch once and rejoin idle at the authored phase | Quiz controller |
| Victory | Ignore repeated results and cancel stale reactions | Transformation then glow, or jump straight to glow | Encounter state |
| Play or replay | Media ready and visible | Advance one cycle from current or zero | Player controls |
| View changed | Matching asset available | Keep the current phase and play state | Viewer |
| Screen removed | Always | Stop callbacks, cancel stale loads and release resources | Host lifecycle |

The included standalone browser helpers live beside this guide under `../scripts/`. In the full distribution see `demo/hosts.html` and `demo/hosts.js` for runnable examples. The host clock utilities accept seconds. Both examples consume the same medium courier sheets.

## Game with an existing update loop

Use the engine's frame callback. Translate WASD, pointer capture, a virtual stick or gamepad into intent. Only the simulation decides how far the player moved. Seed the entry detector with the current overlap on spawn or teleport. For very fast movement use the engine's swept collision events so a frame cannot skip the whole trigger.

```js
const zone = new TurntableHost.Entry(world.overlapsBeacon());
function update(dt, input) {
  const {dx, dy} = world.resolveMovement(input, dt);
  const distance = Math.hypot(dx, dy); // same world units as clip.stride
  const desired = distance > 0 ? "walk" : "idle";
  hero.setState(desired);
  if (distance) heading = Math.atan2(dx, dy) * 180 / Math.PI; // screen Y down
  if (zone.update(world.overlapsBeacon()) && !world.hasBeacon) {
    world.collectBeacon();
    beacon.play("activate", "on");
  }
  const cues = hero.advance(dt, {distance, reduced});
  beacon.advance(dt, {reduced});
  return cues;
}
```

This fragment assumes host-provided world and actor instances. Give reactions a priority if they must block movement. A held key must not restart a clip. Clear input on blur, pointer cancellation and lost capture. Do not pan the world to fake locomotion while the character collides with a wall.

For a web sprite, the bake skill's `player.js` provides Actor, lookup, facing, rect and frameAt. Load it before the manifest scripts. For other engines use the JSON manifest directly. Source cell edge is size plus twice the padding. The destination starts at screen position minus anchor times drawn cell size.

## PixiJS v8

The preceding sample assumes camera-aligned world deltas. For screen pixels that already include camera elevation, use `Turntable.groundStep(dx, dy, pitch, pixelsPerUnit, directions, previousHeading)`. Keep its heading between updates, pass the returned distance to the actor and draw with the returned degrees. Avoid compensating twice. Use `hero.trigger("wave", 1)` on a gesture input. It will resume the most recent state.

Load `scripts/pixi-frames.js` after PixiJS or pass the corresponding module namespace. Use a single shared texture page per clip and direction. The adapter assumes an unscaled, full atlas page. It returns lightweight texture views. This example uses the loaded job JSON, the game's stage and the current frame index.

```js
const page = await PIXI.Assets.load("media/medium/courier/walk-2.webp");
const frames = TurntablePixiFrames(PIXI, page, job, "walk");
const sprite = new PIXI.Sprite(frames[0]);
sprite.anchor.set(...job.anchor);
stage.addChild(sprite);
function show(index, x, y) {
  sprite.texture = frames[index];
  sprite.position.set(x, y);
}
```

Change the page on an action or direction change. Key the cache by asset, tier, clip and direction. Keep the last good frame until the replacement is ready and ignore a response from an earlier request. When the last consumer exits, destroy the sprite, destroy the texture views with `destroy(false)` and unload the source through the asset manager. Never destroy the source while another actor uses it. See [PixiJS sprites](https://pixijs.com/8.x/guides/components/scene-objects/sprite).

## App transport and video

Use `new TurntableHost.Transport(seconds, onEnded)` for a frame-addressable illustration. It starts paused. Call play, pause, replay or seek with a normalized phase from zero to one. Set a positive speed. Tick only from visible active time. The index method holds the last cell at phase one even for a looping source. Seeking alone never issues completion. Keep completion callbacks free of irreversible side effects.

For an isolated widget, `TurntableHost.mountLoop(update, release)` owns a browser clock. It resets elapsed time on visibility changes and calls release on mount, blur, hide and disposal. Release should be safe to repeat. Call its returned cleanup function on unmount. If a framework owns the update loop, feed it the same state and dispose through that framework instead.

For an encoded exercise clip, use the media player's own clock. Wait for metadata, save normalized time as currentTime / duration, pause the outgoing angle, seek the new one to the same phase, apply the prior playback rate and resume only if previously playing. Handle a rejected play request by showing a Play control. Ignore stale seek completions after rapid switching. If exact frame stepping matters more than download size, choose the sprite path. See [HTML video](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/video).

## Native screens

Keep the existing native input and accessibility layer. On Android map screen state and one-time event IDs to clips. Decode sheets off the UI thread, swap on the active screen, draw a source rectangle to an anchored destination and stop advancing when the lifecycle leaves the foreground. In a declarative UI, keep the controller stable across recompositions. Use the same principle in a native game scene. No Android dependency is required to use the portable manifest.

## Acceptance

Test first spawn inside and outside, one press and long press, interruption, reset, navigation away and back, delayed or missing textures, accessibility focus, reduced motion, wrong-answer recovery, and a paused angle switch. Validate the final state even when the animation never renders. Record which tests ran on actual hardware.
