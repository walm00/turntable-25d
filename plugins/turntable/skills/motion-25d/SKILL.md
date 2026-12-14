---
name: motion-25d
description: Author or correct character and object movement in Blender, including walk cycles, gestures, exercise poses, creature motion, mechanical actions and transitions. Use for foot sliding, broken grips or mismatched endpoints.
---

# 2.5D Motion and Contacts

Resolve local scripts and references from this SKILL.md directory. Use absolute project paths for inputs and outputs. Keep the installed plugin folder read-only.

Start with a movement description, frame rate, contact intervals, reference poses, intended event and end state. Use [the pose and marker checks](references/poses.md). Choose between a retargeted action, manual keyframes, rigid pivots or procedural curves. Work in a new action or a copy.

For a looping actor, match pose and velocity at the seam. Preserve the measured stride for distance playback. For an opening prop, keep the base fixed and animate the hinge or rotor. Match the activation's end to the first open frame. For a boss transform, align both skins and mark the first frame where gameplay may move on.

Attach named markers and run `scripts/contacts.py` in Blender. Inspect front and profile at full speed and slow motion. Check lengths, hand/handle drift, floor penetration, cloth intersections and silhouette. A passing marker test cannot certify exercise form. Capture a review clip or a pose strip and document which contacts were actually tested.

Hand off scene path, clip names, inclusive one-shot and exclusive loop ranges, seconds, stride, still phase, contact tolerances, event times and next state. Bake only after the motion is legible at its intended size.
