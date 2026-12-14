---
name: meshy-25d
description: Use Meshy v2 for image-to-model conversion, auto rigging, library search, animation matching, submission, polling and GLB retrieval. Use for provider-specific task decisions and troubleshooting.
---

# Meshy 3D and Animation

Use a distinct private `--receipt` path per approved job so a retry can recover a known task ID or stop after an ambiguous response.

Resolve local scripts and references from this SKILL.md directory. Use absolute project paths for inputs and outputs. Keep the installed plugin folder read-only.

Read [the v2 workflow](references/api.md). Work from this skill directory using Python and Pillow. Check the source views, model origin, budget and rig type. Model creation, rigging and animation are separate decisions. Stop at the requested deliverable. Never create a job for catalog browsing.

Use `python scripts/meshy.py library --type biped --search wave` with an authorized key or supply `--catalog FILE` for a local export. Search the real collection by synonyms. Inspect preview links for the strongest candidates, compare contacts, motion envelope and return pose, then explain the preferred match and one alternative. An unavailable preview remains unreviewed. Never fabricate IDs.

Creation commands default to local validation. Only add `--submit` for authorized jobs. Verify the rig type against the actual rig, confirm action IDs in the current library and record each returned task ID privately. Use `get` to resume, never repeat a submission to check progress. Inspect GLBs and try the chosen action on the actual character. Return artifacts, settings and remaining motion corrections.
