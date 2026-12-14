---
name: blender-25d
description: Set up and check the Blender executable or MCP connection, import GLBs, inspect armatures and animation tracks, and prepare editable 3D scenes for sprite production.
---

# Blender Scene Setup

Resolve local scripts and references from this SKILL.md directory. Use absolute project paths for inputs and outputs. Keep the installed plugin folder read-only.

Read [connection and scene setup](references/setup.md). Prefer a background process for repeatable builds, or a connected Blender session for interactive work. Inspect first. Never clear or overwrite the user's open scene. Treat unknown scenes and scripts as untrusted.

Run `scripts/scene_report.py` in background Blender on the source file. Review mesh count, parent relationships, rest joint locations, material dependencies, active actions and muted tracks. Verify the visible pose at multiple timeline frames. A named action is insufficient evidence of movement.

For local creation, choose either rigid parented pieces or an armature with tested deformation. For import, preserve an untouched copy. Check scale, origin, forward axis, ground, normals, texture links, timeline FPS and extreme poses. Save an editable version and report the exact command, version, inventory, corrections and blockers. The motion step owns creative posing and contact checks.
