---
name: images-25d
description: Generate or revise concept art, clean model reference views and background plates using Codex CLI with Astra or Vercel AI Gateway. Use for image provider selection and configuration before modeling.
---

# 2.5D Image Studio

Resolve local scripts and references from this SKILL.md directory. Use absolute project paths for inputs and outputs. Keep the installed plugin folder read-only.

On Claude Code, use existing art or the direct Gateway adapter for generation unless Astra is explicitly requested. Do not start a second agent just to create a prompt. Neither the local design steps nor the Gateway adapter needs Codex installed.

Read [presets and commands](references/providers.md). Choose the route the user requested. Use an approved reference, consistent framing and one requested view per file. For a first design, compare silhouettes at game scale. For a revision, state what can change and which shapes, colors and markings must stay fixed.

Use Python with Pillow. Plan one image offline without `--submit`. For live Gateway discovery only, `python scripts/images.py models` makes a public network request for IDs and pricing. For Astra verify `codex exec --help` and model access. Astra directs Codex. The configured image tool supplies pixels. Report unsupported model or image-tool access explicitly.

Check permission for the chosen provider, references, count and spend before generation. Never upload art or retry a billable call just to test setup. Leave secrets and private prompts outside releases. Reject a result that changes identity, adds limbs, crops a foot, repeats an object in a plate or paints a checkerboard into an intended alpha channel.

Return the source reference paths, prompt, chosen route, resolved model or agent, resulting dimensions and inspection notes. Keep the approved baseline for every follow-up angle.
