# Meshy v2 workflow

Run commands in this skill directory. Use Python and Pillow. Set `MESHY_API_KEY` privately for live catalog reads, task status, downloads and submissions. Keep separate folders for inputs, returned GLBs and local task records. Use only approved images and check [current pricing](https://docs.meshy.ai/en/api/pricing) before submitting. Creating a model, rig or animation is billable. Each of the following creation examples is a dry run until you add `--submit`.

## 1. Model

For a paid model, rig or animation, include an optional private path such as `--receipt work/courier-model.receipt.json` in the first submission. Use one receipt per account and job, outside the installed skill. The script reserves the path before creating a task and records a hash of the request and its ID, excluding image bytes and credentials. A repeated identical request with that same file returns the saved ID. A changed request or uncertain response stops. Check the provider account before retrying. This is a local safeguard. It cannot deduplicate across different files, missing receipts or machines.

```sh
python scripts/meshy.py model front.png side.png back.png --faces 30000 --texture 2k
python scripts/meshy.py model front.png --geometry-only --faces 15000
```

[Multi-image to 3D](https://docs.meshy.ai/en/api/v2/multi-image-to-3d) accepts one to four individual views, front first. Use a single pose. Change only the camera. The adapter sends data URIs, defaults to meshy-7.5 and uses triangular remeshing. Use `--model` to select a supported alternative. A small fixed sprite rarely benefits from huge source textures. Try 2k first. Reserve 4k or 8k for large close-ups or fine markings. `--pbr` adds material maps for lighting tests. Geometry-only omits texture controls. A target face count is an aim, not a guarantee.

After an approved submit, save the returned ID. Each stage uses the same retrieval command with a fresh file.

```sh
python scripts/meshy.py get MODEL_TASK_ID --wait 600 --save model.glb
```

Use `get ID` for one check. The wait loop checks every five seconds until the limit or completion. A timeout does not cancel the remote job. Reuse its ID. On failure check task errors before a new POST. Download promptly before links expire. No API credentials are forwarded to the download host. Check the actual model for joined limbs, artifacts, orientation and embedded textures. Stop here for static objects or manually hinged parts.

## 2. Rig

```sh
python scripts/meshy.py rig MODEL_TASK_ID --type biped --skeleton mixamo --height 1.7
python scripts/meshy.py rig MODEL_TASK_ID --type quadruped
python scripts/meshy.py get RIG_TASK_ID --wait 600 --save rig.glb
```

[Auto-rigging](https://docs.meshy.ai/en/api/v2/rigging) uses a model task ID in this adapter. Set height only when real scale is known. See `rig --help` for skeleton choices. Match the destination bone convention. For custom Blender animation try `blender_rigify_basic_human` after checking the target rig. A skeleton template alone cannot provide animator controls. `--fingers` is for appropriate triangle bipeds with distinct hands. Quadrupeds omit fingers and templates. Inspect head, hips, limbs and bone positions in the imported file. For additional limbs or wings, plan custom controls.

## 3. Discover and compare moves

```sh
python scripts/meshy.py library --catalog references/waves.json --search wave
python scripts/meshy.py library --type biped --save bipeds.json
python scripts/meshy.py library --catalog bipeds.json --category WalkAndRun --search walk
python scripts/meshy.py library --type quadruped --search walk
python scripts/compare.py references/waves.json shortlist.html
```

Open the generated page locally to compare candidates. Replace the sample path with a saved catalog to review more actions. Filter on names, IDs, rig type or category. Each Load preview button requests one GIF from Meshy's CDN. The local page makes no requests before that. If a link is missing, verify the action in the current library.

The two local greetings are examples from the [animation reference](https://docs.meshy.ai/en/api/v2/animation). The full authenticated `GET /openapi/v2/animations/library` returns the complete collection. A saved catalog contains only the requested rig and filters. Keep a date on snapshots. Without a key, browse the [public animation library](https://docs.meshy.ai/en/api/animation-library). Refresh before spending. A name match alone never proves an action fits.

1. State the intent and hard constraints. For a welcome with a bag in the left hand, require the free hand, planted feet and enough headroom.
2. Filter by rig first. Try alternate terms such as wave, greet, hello, sway or cheer separately. The local search combines terms with AND across name, key and subcategory. Search categories separately when appropriate.
3. Review each shortlisted preview URL if accessible. Inspect first, largest extension, contact and final poses. Record action ID, key, rig, which hand, root motion, prop interference, entry and exit, readability at game size and remaining uncertainty. Discard wrong contacts, wrong hands and visible clipping.
4. For a greeting compare 28 and 290. Choose the more legible gesture that fits the available space. Verify on the actual rig before making it the default. The offline sample provides metadata only. If paid jobs are out of scope, author the gesture locally with the motion-25d workflow.

## 4. Animate and download

```sh
python scripts/meshy.py animate RIG_TASK_ID --type biped --actions 28 --catalog references/waves.json
python scripts/meshy.py animate RIG_TASK_ID --type biped --actions 28 290
python scripts/meshy.py animate RIG_TASK_ID --motion EXISTING_MOTION_TASK_ID
python scripts/meshy.py get ANIMATION_TASK_ID --wait 600 --save welcome.glb
```

[Animation](https://docs.meshy.ai/en/api/v2/animation) takes a **rig** ID. Choose one action, up to ten unique actions in order, or a completed motion task for a biped. Multiple actions incur separate charges. The adapter checks live IDs against the declared rig type on submission. It cannot infer the actual rig type from a task ID. A local catalog is for offline checks only. An existing motion ID can come from Text to Motion or Video to Motion. The adapter does not create those tasks.

Import the GLB and inspect all actions and muted tracks. Scrub real poses before choosing the timeline. Check ground drift and clip endpoints, then bake a small proof. Keep IDs and signed links out of the publishable manifest.
