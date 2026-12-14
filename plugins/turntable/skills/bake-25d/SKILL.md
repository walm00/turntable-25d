---
name: bake-25d
description: Plan frame budgets, render an animated Blender scene to directional 2.5D WebP sprites, pack atlases and wire a 2D app player. Use when an asset is ready to bake or its runtime needs debugging.
---

# Bake 2.5D sprites

For an existing manifest or bake25d pack, camera projection, events or engine export, use [angles and connectors](references/angles.md). A finished pack can go directly to review without re-rendering.

Resolve local scripts and references from this SKILL.md directory. Use absolute project paths for inputs and outputs. Keep the installed plugin folder read-only.

Start with the intended camera, displayed size, movement directions, action triggers, target memory and rights to the source. Inspect existing art and runtime contracts. If a number is unknown, name a provisional budget and run a small proof.

1. Inspect the prepared timeline, ground origin, facing and camera. If only a concept, mesh or unposed rig exists, identify the missing inputs before rendering.
2. Read [Build and integrate](references/build.md). Write the shot list as JSON. Run `python scripts/plan.py shots.json`. Choose the smallest tier that preserves the action at display size. A single fixed camera often needs only one direction.
3. Use a copy of the Blender scene. Render a neutral pose plus the largest extension first. Inspect front, profile and back, the actual play size, and a contrasting backdrop. For planted feet or grips, use named marker checks from the motion-25d skill if available and inspect intermediate poses. Correct source motion before a full bake.
4. Bake to a fresh directory, pack, and check every page, grid, anchor and decoded-byte estimate. Verify the last-to-first seam or the destination pose of each one-shot. Keep the approved proof and provenance separate from distributable files.
5. Connect an explicit application event to an action and verify the return state, repeated input, late or missing textures, reduced motion and offscreen behavior. Keep the camera transform separate from simulation. Use `scripts/player.js` as a working Canvas adapter or port its math.

Paths are relative to this skill. Report the artifacts, source and camera assumptions, snapshot count, disk and decoded costs, tests and remaining visual or device checks. Never claim a provider job, anatomy review or target-device result from an offline proof.
