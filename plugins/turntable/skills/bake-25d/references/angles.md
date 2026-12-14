# Camera, connectors and troubleshooting

## Pick the camera before choosing a tier

Elevation means degrees **above the horizon** in this toolkit. If your engine measures the view from overhead, use 90° minus that angle. Yaw is a separate choice. South faces the viewer, then southeast, east, northeast, north, northwest, west and southwest. Use an asymmetric feature to catch a reversed export. A front view alone cannot reveal a left/right mistake.

| Elevation | Ground circle height / width | Try it for |
| --- | ---: | --- |
| 0° | 0 | Front or side illustrations. Obtain depth from world data |
| 15° | 0.259 | Shallow paths such as the courier demo |
| 25° | 0.423 | Angled stage with visible feet |
| 30° | 0.500 | A 2:1 ground ellipse |
| 35.264° | 0.577 | Isometric view when paired with a 45° yaw to the ground axes |
| 60° | 0.866 | A steep map view |

This assumes an orthographic camera with no roll and matching horizontal and vertical units. Measure the ellipse of a *known round* ground feature. An ellipse 200 pixels wide and 100 tall suggests 30°. A painted oval can be deliberately distorted. Do not infer the camera solely from a stylized shadow.

## Fix a walk that slides diagonally

If you have world-space displacement after collision resolution, use it directly in camera-aligned axes. Only undo projection when your input is a projected screen displacement. Subtract camera pan first. At 30°, a 50 px movement toward the bottom of the screen covers as much ground as a 100 px movement to the right. At zero elevation there is no unique depth solution.

```js
// Keep heading between updates. For Turntable the drawn size is the cell width.
// For an imported bake25d pack it is the standing height.
let heading = null;
function walk(actor, dx, dy, drawnSize, dt) {
  const job = actor.job;
  const step = Turntable.groundStep(dx, dy, job.pitch, drawnSize / job.span,
                                    job.directions, heading);
  heading = step.heading;
  actor.setState(step.distance ? "walk" : "idle");
  const cues = actor.advance(dt, {distance: step.distance});
  return {degrees: step.degrees, cues};
}
```

The previous direction holds for another 12% of one sector beyond the midpoint. For eight directions that is 5.4° of extra travel before switching. Pass zero as the final margin for exact nearest-heading selection. At rest the last direction holds. Use the same projection ratio on the ground shadow. A changing tilt needs a separate bake per selected elevation and a small dead band to keep the camera from switching packs on every tick.

## One-shot actions and events

Start the Actor in a loop. Use `setState("idle")` or `setState("walk")` even while an action is active. Call `trigger("wave", 1)` on an input edge. The current action rejects lower priorities and accepts equal or higher ones. On completion the latest loop starts. Use `play(name, next)` for direct control, including cancellation or an explicitly held final frame. A new play resets the clock. Split the host update at a transition if exact sub-frame carryover matters.

Give a clip an optional `events` list, for example `[{"name":"hello","at":0.48}]`. The planner moves that cue to the first suitable sampled pose. A 12-cell one-shot uses pose index 6, displayed halfway through. The returned event contains the source clip, sampled frame, name and crossing time. Use this for sound or particles. Keep progression in the host so missed textures or skipped animation cannot block it.

`advance` returns the crossed cues in order. New runs include an event at zero on first positive motion. A stopped clock and reduced motion emit none. Distance advances a stride clip directly. Active elapsed time is capped at 50 ms unless you opt into `catchUp: true`. Reset the clock after a hidden tab. Events belong to the clip that was active on entry, even when the actor returns to idle in the same update. Do not apply a distance delta and elapsed time as separate updates.

## Open another pack or export for an engine

Run from the bake skill folder with Node. The optional third argument is a hard limit in MiB for **all** decoded pages. Use a fresh output directory.

```sh
node scripts/atlas.cjs path/to/manifest.json work/native-atlas 48
node scripts/atlas.cjs path/to/pack.json work/imported-atlas 96
```

Open the output's `preview.html` to compare headings, play a move slowly and inspect individual cells. Keep this review folder together. The exporter checks declared rectangles and supplied SHA-256 values before copying unchanged image files. Older packs without hashes only get layout checks. The browser decodes the images. These checks do not prove good movement or measure actual device memory.

The output includes one TexturePacker-style JSON hash per page, named like `walk-2.webp.json`. Its frame keys use clip/direction-index/frame, for example `walk/2/0003`. An animation split across pages must be assembled in frame order. The original manifest is retained as `source.json` for stride, cues, scale and markers. Flip aliases reuse the physical frame and must be applied by the host. The PixiJS v8 test compares all 12 poses of a native walk page against the direct adapter. Other engines need their own import check.

For direct Canvas playback, pass a trusted parsed bake25d v1 JSON object and its base URL (ending in a slash) to `new Turntable.Actor(pack, base, "idle")`. Use the same player script for either format. Call `actor.sample(degrees)` for the file, source rectangle, normalized anchor, flip and physical row. For imported markers call `actor.marker("hand", degrees, height, event)` with a marker name actually in the pack. Add the returned offset to the actor's ground point. Missing markers return null.

The bridge reads finished bake25d packs. Its editable actor files, pose JSON, per-bone solver and model generation CLI are separate authoring tools. The Turntable baker consumes a prepared Blender timeline. Do not pass an actor specification to `plan.py`.

## Symptoms worth checking before another render

| Symptom | First check |
| --- | --- |
| Heading changes make the lighting pulse | Keep lights stable relative to the camera. Turntable moves the camera and lights together. Rotating the model under a fixed rig also works |
| A pose pops between actions | Compare the release frame with the exact receiving phase, including anchor and scale. Adjust the tail of the outgoing action |
| A spot floats beside a moving hand | Look up the marker at the cue's frame, even when a long tick has already changed the pose |
| Two skins flash transparent | For aligned opaque silhouettes keep the old layer solid while fading the replacement over it |
| An arm or badge swaps sides | Disable mirroring for asymmetric designs. Use actual views. A symmetric eight-way set can reuse three directions |
| A figure looks correct alone and slips on the map | Check ground projection, distance per stride, and whether the collision solver actually allowed movement |
| A mobile preview stutters when turning | Measure the decoded working set, preload adjacent headings and retain the last good page until its replacement arrives |
| A rig folds oddly | Check the joint locations, bend direction and contact points before trusting the bone names |

For a fixed mascot, reduce directions to one before sacrificing resolution. For crowds, try a smaller displayed size before reducing motion samples. Halving both cell dimensions roughly quarters pixel storage. Increasing elevation count, skins or headings increases it linearly.
