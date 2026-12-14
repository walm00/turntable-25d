# Choose a renderer by what the viewer can change

Ask two questions separately. What produces the artwork? What must run on the device? The answers can involve different tools.

- **Blender** authors and renders 3D geometry, rigged motion, materials and lighting. Keep the editable scene even if the shipped product uses only pixels.
- **Three.js** is a JavaScript 3D library. It can animate a GLB in a browser during production or at runtime. Its [WebGLRenderer](https://threejs.org/docs/pages/WebGLRenderer.html) uses WebGL 2. Its [WebGPURenderer](https://threejs.org/docs/pages/WebGPURenderer.html) can use WebGPU and fall back to a WebGL 2 backend.
- **WebGL** is a [browser graphics API](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API) for GPU drawing. Three.js and PixiJS can both use it. A WebGL scene can be entirely 2D. Writing raw shaders and buffers is usually unnecessary unless the host already has a custom renderer.
- **PixiJS** manages 2D sprites, shared textures, containers and effects. The [v8 renderer guide](https://pixijs.com/8.x/guides/components/renderers) recommends WebGL for production. Evaluate WebGPU against the actual device fleet, compatibility requirements and fallback path. Avoid promising a speedup without measurements.
- **Canvas 2D** draws a rectangular part of a sprite sheet using [drawImage](https://developer.mozilla.org/en-US/docs/Web/API/CanvasRenderingContext2D/drawImage). It works well for small scenes and app widgets. A canvas element can also host WebGL. Inspect the requested context before identifying the renderer.
- **HTML video** plays encoded frames. **SVG** keeps shapes and transforms editable at runtime. **Native drawing** lets Android or another app host consume the same baked sheets without adding a browser.

## Decision table

| Interaction | First choice | Main cost or limitation | Reconsider when |
| --- | --- | --- | --- |
| A player pauses, slows, repeats and switches between two exercise views | Render both angles in Blender. Encode synchronized videos and drive a native or HTML media player | Every additional angle or variant is another asset. Seeking can be imprecise | Users need arbitrary rotation, live body changes, or editable form |
| Inspect an exact pose on a transparent background | Frame-addressable sheets with Canvas 2D or native drawing | Decoded memory and bounded texture size | Only linear playback matters or many angles inflate the set |
| Recolor or reshape a flat figure, highlight joints, vary a pose | SVG or Canvas with a small 2D rig | Joint coverage and depth ordering need deliberate work | Silhouettes must stay correct under arbitrary camera orbit |
| Responsive boss reaction, transformation or companion | Separate baked clips, one-shot events and an idle loop | Each transition needs a matching pose and placement | Runtime must change lighting or geometry continuously |
| Scrolling map with many units | Directional atlases with PixiJS and a WebGL backend, shared by every matching unit | Texture upload, state changes, overdraw and cache pressure | Free camera motion or independent equipment makes the atlas explode |
| Freely rotating personalized avatar or live 3D equipment | GLB with Three.js, skinned animation and an appropriate renderer | Load time, rig/texture memory, shader warmup, power use and support | The camera contract collapses to a few fixed views |
| A small interactive web illustration | Canvas 2D and a host-owned clock | Per-object drawing and manual interaction logic | Profiling shows object count, filters or draw load is the bottleneck |

## Three practical pipelines

**Strategy map.** Import a rigged GLB into Three.js. Use an orthographic camera with fixed span and origin, transparent output and stable lighting. Play the intended action on an animation mixer. For N looping samples set absolute time to duration × i/N, with mixer time scale one. For a held clip include its final pose, use a clamped ending and check the last frame. Rotate the heading around the ground origin and capture each result. A browser bake needs a working graphics context, a stable rendering environment and decoded textures before capture. The packaged baker runs in Blender. A Three.js baker is an alternate upstream producer, not included. See [AnimationMixer](https://threejs.org/docs/pages/AnimationMixer.html).

Eight headings × sixteen frames × four pitches = 512 images per clip. At 128 px square, the unpadded RGBA total is 32 MiB. One pitch is 8 MiB. Share textures across actors and keep only active pitches resident. Use hysteresis when tilt changes near a boundary. This toolkit packs one direction per file, while some engines put every heading into rows of one atlas. Read the actual grid.

**Personal exercise demonstration.** Use a consented reference, inspect the rig, key the movement and track hand/foot contacts through the full cycle. Render the same timeline twice from different cameras. At 24 fps a three-second repetition needs 72 output frames per angle. For a genuinely symmetric movement only, indices 0 through 36 followed by 35 down to 1 make one 72-frame cycle with no doubled endpoints. Otherwise author both halves. Check timing, floor contact and angle changes visually. Keep the user's photo, measurements and model out of public examples.

**Native boss encounter.** Keep game logic in the host and supply the artist's idle, reaction, transformation and final loop as transparent pages. A miss can play a one-second reaction that returns at frame 12 of a 12 fps idle loop. Victory interrupts the reaction and starts a different one-shot. With reduced motion or missing pages show the resulting state immediately. Never make unlocking depend on finishing a clip.

## Decide with a measurement

At the target viewport and resolution, compare identical content and controls on a representative low-end device. Record first visible frame, warm and cold loads, frame-time percentiles, peak resident memory, download bytes, angle-switch delay, skipped input and recovery from backgrounding. A 60 Hz target leaves 16.7 ms per frame for the whole application. A 12 fps sprite animation can share that 60 Hz loop. It need only change texture when its sampled pose changes.

Do not directly compare encoded video bytes with GPU memory. For atlases budget the padded width × height × four bytes per decoded page, plus measured caches and copies. For video measure decode surfaces and switching latency. For live 3D include mesh, texture, pipeline and render target costs. Test denied or lost GPU contexts, unavailable codecs and slow loading. Fall back to a poster or basic sprite renderer and keep controls available.
