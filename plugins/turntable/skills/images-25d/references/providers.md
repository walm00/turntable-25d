# Selecting an image route

Run from the skill folder. Install Python and Pillow. Use a new destination directory per result. Inputs are UTF-8 prompt files and optional PNG, JPEG or WebP references. No upload or generation occurs on a local dry run.

```sh
python scripts/images.py astra --prompt references/courier.txt --out work/concept
python scripts/images.py draft --prompt references/courier.txt --out work/draft
python scripts/images.py turnaround --prompt references/profile.txt --ref approved.png --out work/profile
python scripts/images.py turnaround --prompt references/back.txt --ref approved.png --out work/back
python scripts/images.py landscape --prompt references/ridge.txt --out work/ridge
```

Use `python scripts/images.py models` for a networked Gateway catalog check. Append `--submit` to an image plan for one authorized generation. Never append it to each preset just to compare prices. Store credentials in the environment. Keep generated art, prompts and provenance under your own access controls. The adapter verifies the output file and reports format and size. Inspect the result visually before continuing.

## Presets

These are starting choices for an art test. They have not been ranked in a paid benchmark. A size below is a request. Validate the returned dimensions and alpha. The reference limits are conservative adapter limits.

| Preset | Route and request | Reason to try | Tradeoff |
| --- | --- | --- | --- |
| astra | Codex agent gpt-6.3-astra with built-in image tool | Useful when the agent must reason about the brief and inspect attached art | Requires a signed-in CLI, access to the agent and a working image tool. CLI model selection does not pin the image backend |
| draft | google/gemini-3.1-flash-image, default dimensions | Explore competing silhouettes or a quick revision | Less control over returned dimensions in this preset |
| iterate | openai/gpt-image-2.6-flare, 1024 square | Try small iterative changes from one baseline | Token billing makes cost depend on the job |
| detail | openai/gpt-image-2.6-sunburst, 1024 square | Compare an alternate final treatment on the same brief | Similar text instructions can produce different shapes. Compare against the locked design |
| turnaround | bfl/flux-3.1-image, 1536 square, up to four references | Reconcile face, side, palette and prop references | More pixels and inputs to inspect. Conflicting references cause drift |
| landscape | openai/gpt-image-2, 1536 × 1024 | Wide environment source plate | Allow for crop and overscan to fit the game camera |
| illustration | recraft/recraft-v4.1-pro, default dimensions | Explore a graphic painted direction | Generation only here. No reference editing or vector export in this preset |
| edit | openai/gpt-image-2, 1024 square, one required reference | Correct a single reference while preserving identity | No region mask in this adapter. Check unchanged areas manually |

**Astra.** Check `codex --version`, `codex login status` and `codex exec --help`. The script starts an ephemeral workspace-write run in a fresh directory, passes the prompt on stdin and attaches references using repeated `--image` flags. Use only a trusted art brief. A Codex run is an agent session that can invoke tools. Review the working environment accordingly. If the requested model or tool is unavailable, stop and name the limitation. See the [CLI reference](https://developers.openai.com/codex/cli/reference/).

**Gateway.** Set `AI_GATEWAY_API_KEY` or `VERCEL_OIDC_TOKEN` server-side. The public [catalog](https://ai-gateway.vercel.sh/v1/models) includes provider metadata and dimension or token pricing. The script rechecks the ID before a POST. Use the [OpenAI-compatible image routes](https://vercel.com/docs/ai-gateway/modalities/image-generation/openai) for generations or JSON edits with base64 references. Catalog presence cannot verify account access, input combinations or cost. A request failing after acceptance may still be billable. Inspect usage before retrying.

## Compare two candidates fairly

Hold the brief, locked reference, camera, evaluation size and allowed attempts constant. Record model ID, actual dimensions, observed duration, actual charge and rejected attempts. Compare silhouette at game size, number and placement of parts, consistency across angles, separation of limbs, alpha and agreement with the palette. Reject missing or extra anatomy and count errors first. Choose the lowest cost per **accepted** image among those that pass. Separate a concept winner from the model that preserves it best during revisions.
