---
name: turntable-25d
description: Coordinate a multi-stage 2.5D art production request from a concept or existing asset to a tested game scene. For a single stage prefer the corresponding specialist.
---

# Turntable 2.5D

Resolve local scripts and references from this SKILL.md directory. Use absolute project paths for inputs and outputs. Keep the installed plugin folder read-only.

For plugin installs, use the host's available skill names under the `turntable:` namespace. Claude Code exposes `/turntable:bake-25d` for example. For standalone installs use bare skill names. If routing is unavailable, read the corresponding installed sibling SKILL.md directly.

Inspect the current source, target app, art rights, budget and acceptance criteria. Start at the earliest missing deliverable. Use the named sibling skills when available, reading only those needed. A single-stage request can stop at that handoff. No external job is implied by choosing a route.

| Need | Specialist | Handoff |
| --- | --- | --- |
| Character, creature or prop design | `character-25d` | Identity, scale, parts, contact points and required views |
| Generate or revise art | `images-25d` | Approved neutral front, profile and back images or separate background plates |
| Hosted modeling and stock motion | `meshy-25d` | Reviewed GLB, checked rig type and exact clip IDs |
| Local creation or import | `blender-25d` | Editable scene and inventory of rigs and tracks |
| Custom action or corrections | `motion-25d` | Tested timeline ranges, transitions, stride and contacts |
| Sprite sheets | `bake-25d` | Packed pages, manifest, player and budget |
| App or game controls | `integrate-25d` | Renderer choice, event bindings, input, playback and lifecycle tests |
| Layered environment | `parallax-25d` | Camera factors, aligned art and playable scene |

Choose the runtime with integrate-25d before producing images. A guided exercise may only need video. A freely rotating view may require live 3D. For a sprite scene, use the design brief to generate views, then check those views against it. Skip hosted generation when the user has a model or the subject is best built locally. Background work can proceed independently once camera and horizon agree. Never force a fixed object through a character rig.

Keep a short per-asset record using [the example](references/asset.json). Preserve local paths, origin, scale, clip source, approved limits and acceptance evidence. An absent skill is a missing helper, not proof the task is impossible. Use equivalent existing tools or state the exact missing input. Never silently change providers.

Check the final scene against the brief at actual display size. Exercise an entry event, repeat it, interrupt it, switch direction, pause and test reduced motion. Report actual frame counts, WebP bytes, decoded page sizes and any remaining provider or device checks.
