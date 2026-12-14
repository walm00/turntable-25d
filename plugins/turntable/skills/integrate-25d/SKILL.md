---
name: integrate-25d
description: Choose Canvas, PixiJS, Three.js, native drawing or video for an actual app or game. Connect animation to host events, input, playback controls, scheduling and teardown. Use after or before baking to decide the runtime contract.
---

# 2.5D App and Game Integration

Use the bake-25d angle and connector guide for projected movement, priority actions, cue timing and bake25d pack imports when available. The direct PixiJS frame helper expects a native unscaled Turntable page. Use the atlas exporter for cropped or multi-page sources.

Start in the actual host project. Identify its update loop, input system, lifecycle, renderer, media loader, accessibility settings and source of truth for progress. Use [the rendering guide](references/rendering.md) before choosing an asset format. Separate the tools that author a move from the tools that display it.

1. Write a mapping for each host event. Specify the guard, clip, clock, interruption rule, next state and static fallback. Observe actual event names and units in the host. A timer or example button alone cannot verify the real flow.
2. Follow [the integration recipes](references/host.md). Prefer the existing clock. Use the pure controls in `scripts/host.js` for a single-pass timeline and zone entry, or port them. `scripts/pixi-frames.js` creates shared frame textures from a loaded PixiJS v8 atlas. Resolve code from the skill folder and write project files in the host workspace.
3. For game controls, use actual displacement after collisions, release inputs on blur or pointer cancellation and keep hit tests in world space. For app controls, preserve position across angle changes and expose play, pause, replay, speed, seeking and an accessible static state.
4. Bind the real screen or scene. Stop on exit, discard stale loads, release resources and ensure remounting adds no duplicate listeners. Keep rewards and progress independent of frame delivery.
5. Exercise keyboard and touch, long frames, loss of focus, visibility changes, held controls, rapid re-entry, missing pages, reduced motion and final-frame behavior. Report exactly which host paths, input devices, browsers and target devices were tested. Distinguish an example from a deployed integration.
