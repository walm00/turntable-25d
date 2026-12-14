---
name: parallax-25d
description: Design and implement layered backgrounds, scrolling foregrounds, camera tracking and depth cues in 2D game or app scenes. Use when scenery must move around anchored actors and interactions.
---

# 2.5D Parallax and Environments

Resolve local scripts and references from this SKILL.md directory. Use absolute project paths for inputs and outputs. Keep the installed plugin folder read-only.

Inspect the camera, viewport, terrain plane and how the host converts pointer input to world space. Read [layer layout and checks](references/layers.md). Plan separate sky, distant silhouettes, midground, interactive plane and foreground. Give each plate a horizon, dimensions, overscan, depth factor, motion limit, repeat rule and alpha requirement.

Use `scripts/layers.js` for tiled horizontal placement or port its math. Keep game actors, their shadows and interactive objects on the same transform. Sort overlapping actors by projected feet. Keep decorative drift out of trigger and collision coordinates.

Verify seams on both sides, teleports, resizing, parallax disabled, paused and reduced motion. Test a tracked actor and a clickable object over the same ground point. Return the actual layer settings, artwork requirements, code and evidence at two viewport sizes.
