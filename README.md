# Turntable 2.5D

I built a strategy game, a kids’ learning app and a personal health coach. By the time I was watching a little 3D version of myself do bench dips, I realized I’d reached for the same animation trick three times.

**Make the movement in 3D. Render just the views people will use. Let the 2D app decide what happens next.**

I put the workflow into **Turntable 2.5D**, a toolkit you can use from the command line or as a plugin for Claude Code and Codex.

**[Try the live demo](https://walm00.github.io/turntable-25d/demo/)** · [Read the story](https://walm00.github.io/turntable-25d/article/) · [Watch the three projects](https://walm00.github.io/turntable-25d/showcase/) · [Download the toolkit or plugin](https://github.com/walm00/turntable-25d/releases/latest)

![A courier walks along a mountain trail, turns and waves as a beacon lights up](docs/ridge.gif)

## Try it in a minute

Open [Signal Ridge](https://walm00.github.io/turntable-25d/demo/) in your browser. To play offline, [download the full toolkit](https://github.com/walm00/turntable-25d/releases/latest), unzip it and open `demo/index.html`. You won’t need Blender, an API key or a coding agent to try it.

1. Choose **Walk** and turn the courier around. Watch the backpack come into view. The browser is picking frames from a sprite sheet.
2. Switch between **Minimum**, **Medium** and **Best**. See if you can tell the difference at game size. Then [look at the memory cost](#choose-a-budget).
3. Turn **Parallax** off and back on. Watch the mountains and the grass at the bottom of the screen.

Now try the same walk with two different sets of controls. In [the game](https://walm00.github.io/turntable-25d/demo/hosts.html), hold **Right** to reach the beacon. In [the app](https://walm00.github.io/turntable-25d/demo/hosts.html#app), pause halfway through a step and switch from the front to the side. The pose stays put. Both examples also run offline from `demo/hosts.html`.

## The three projects behind Turntable

[I built two games and a personal coach. I kept using the same 2.5D trick.](https://walm00.github.io/turntable-25d/article/) The article walks through the animations below, from keeping a foot planted during a turn to choosing how many frames to render.

| [MiniZini](https://minizini.lv/) | [Teolands](https://teolands.com/) | Personal Coach |
| :---: | :---: | :---: |
| [![Sarraks flinches and his city lights up](https://walm00.github.io/turntable-25d/showcase/minizini.gif)](https://minizini.lv/) | [![One unit walks in eight directions from three camera angles](https://walm00.github.io/turntable-25d/showcase/teolands.gif)](https://teolands.com/) | ![My avatar does a bench dip from two synchronized views](https://walm00.github.io/turntable-25d/showcase/coach.gif) |
| A wrong answer and a win | Eight directions, one walk | Two views of the same rep |

[Watch the larger clips and pause on a frame](https://walm00.github.io/turntable-25d/showcase/). I made these animations before I put the toolkit together. The project previews and the article’s compilation video are for viewing only and are excluded from the MIT and CC0 licenses.

**[MiniZini](https://minizini.lv/)** is a Latvian learning app where kids in grades 1–4 earn screen time by practising maths. In its Zinnora game, a tortoise named Sarraks carries a city on his back. Get an answer wrong and he ducks into his shell. Win the round and the city lights up. I animated both reactions in Blender and let the game trigger them.

**[Teolands](https://teolands.com/)** is a real-time strategy game where you lead a country on a world map and decide who to trade with, ally with or fight. I needed units to turn halfway through a step. I used Three.js to render a Meshy walk cycle from eight directions, with 16 frames per row. PixiJS picks the row from the unit’s heading and the frame from how far it’s traveled. [Play the free browser demo](https://demo.teolands.com/).

**Personal Coach** is a fitness app I built for myself so I can pause an exercise and study the same movement from different angles. I made the avatar from a photo of myself. Meshy gave me a model and a rig. Keeping my hands on the bench through a dip took some work in Blender. Two synchronized videos let me check my elbows in a three-quarter view and in profile.

That’s the question I’d ask before rendering anything for your project. **What does the person holding the controls need to be able to change?** The [renderer guide](plugins/turntable/skills/integrate-25d/references/rendering.md) walks through the choices.

## See all eight angles at once

Run this from the full toolkit with Node, then open `work/angles/preview.html`. Scrub through the walk and watch the footstep cues. You can also point the command at a bake25d v1 `pack.json`. The output includes a TexturePacker-style JSON file for each unchanged image page. The last number is an optional decoded memory limit in MiB.

```sh
node plugins/turntable/skills/bake-25d/scripts/atlas.cjs demo/media/medium/courier/manifest.json work/angles 36
```

The [angle and connector guide](plugins/turntable/skills/bake-25d/references/angles.md) explains why a diagonal walk can slide, when to mirror a view, how to interrupt a gesture and how to attach an effect to the frame that shows it.

## What you can build with it

The courier and beacon are original examples you can take apart and reuse. The game and Coach source assets stay with their respective projects.

- **Make an asset.** Start with [the editable courier and beacon](examples/studio.py), bring your own rig or use the [optional Meshy workflow](plugins/turntable/skills/meshy-25d/references/api.md).
- **Check the motion.** [Test a planted foot or a moving grip](plugins/turntable/skills/motion-25d/references/poses.md), then [bake and pack the frames](plugins/turntable/skills/bake-25d/references/build.md).
- **Hook it up.** Follow [the game and app source](demo/hosts.js) or use the [integration guide](plugins/turntable/skills/integrate-25d/references/host.md) to connect your own controls. The examples use Canvas 2D. The [PixiJS adapter](plugins/turntable/skills/integrate-25d/scripts/pixi-frames.js) reads the same sheets.

## Install the plugin

Extract either the plugin or the full toolkit. Run the commands for your host from the folder containing `plugins/`. Keep that local marketplace folder in place.

**Claude Code**

```sh
claude plugin install turntable --marketplace ./
```

For just one session use `claude --plugin-dir ./plugins/turntable` instead. In Claude Code try `/turntable:turntable-25d Plan a local eight-way walk and a beacon. No uploads.`

**Codex**

```sh
codex plugin marketplace add .
codex plugin add turntable@turntable-tools
```

Open a new session and select `turntable:turntable-25d` from the skills picker. Try asking Turntable to plan the same walk and beacon. [Setup, verification and removal](docs/plugin.md) covers both hosts and the smaller plugin download.

The two manifests point to the same [skill tree](plugins/turntable/skills). All stages support existing artwork or local tools. Vercel AI Gateway is available directly from either host. Codex CLI is needed only for the optional Astra image route. There are no automatic uploads or install hooks.

## Choose a starting point

Use `/turntable:<skill>` in Claude Code or select `turntable:<skill>` in Codex. Individual skill folders can also be copied independently. The demo and build tools use the full repository layout.

| Skill | When to use it | Practical starting point |
| --- | --- | --- |
| [turntable-25d](plugins/turntable/skills/turntable-25d/SKILL.md) | Coordinate several stages | [Example handoff record](plugins/turntable/skills/turntable-25d/references/asset.json) |
| [character-25d](plugins/turntable/skills/character-25d/SKILL.md) | Define a hero, creature, boss or prop | [Silhouette and parts](plugins/turntable/skills/character-25d/references/art.md) |
| [images-25d](plugins/turntable/skills/images-25d/SKILL.md) | Make concept art, model views or scenery | [Astra CLI and Gateway presets](plugins/turntable/skills/images-25d/references/providers.md) |
| [meshy-25d](plugins/turntable/skills/meshy-25d/SKILL.md) | Model, rig, find clips and download GLBs | [API options and visual shortlisting](plugins/turntable/skills/meshy-25d/references/api.md) |
| [blender-25d](plugins/turntable/skills/blender-25d/SKILL.md) | Connect, import or inspect a scene | [CLI and MCP setup](plugins/turntable/skills/blender-25d/references/setup.md) |
| [motion-25d](plugins/turntable/skills/motion-25d/SKILL.md) | Author a custom move and test contacts | [Pose and constraint guide](plugins/turntable/skills/motion-25d/references/poses.md) |
| [bake-25d](plugins/turntable/skills/bake-25d/SKILL.md) | Budget, render, pack and trigger sprites | [Manifest and player](plugins/turntable/skills/bake-25d/references/build.md) |
| [integrate-25d](plugins/turntable/skills/integrate-25d/SKILL.md) | Connect the host app or game, controls, events and lifecycle | [Renderer selection](plugins/turntable/skills/integrate-25d/references/rendering.md) |
| [parallax-25d](plugins/turntable/skills/parallax-25d/SKILL.md) | Build layered environments | [Camera factors and tile math](plugins/turntable/skills/parallax-25d/references/layers.md) |

Try *Use Turntable to turn my existing rig into an eight-way courier with one fixed beacon and a scrolling background. Keep everything local.* For a single task, try *Use the Meshy skill to compare the two sample greetings without creating a job.*

### Try the provider tools without submitting anything

```sh
python plugins/turntable/skills/images-25d/scripts/images.py astra --prompt plugins/turntable/skills/images-25d/references/courier.txt --out draft
python plugins/turntable/skills/images-25d/scripts/images.py turnaround --ref docs/front.png --prompt plugins/turntable/skills/images-25d/references/profile.txt --out profile
python plugins/turntable/skills/meshy-25d/scripts/meshy.py model docs/front.png docs/profile.png docs/back.png
python plugins/turntable/skills/meshy-25d/scripts/compare.py plugins/turntable/skills/meshy-25d/references/waves.json shortlist.html
```

The commands above use Python and Pillow. Open the shortlist locally. Only the preview buttons access external GIFs. The sample contains two documented actions, while live Meshy library search requires an API key. Image creation and Meshy job creation require explicit `--submit`. Gateway catalog discovery is public. Presets are candidates to evaluate on your own art.

## Start with eight pictures

| Front | Profile | Back | Largest gesture |
| --- | --- | --- | --- |
| ![Front](docs/front.png) | ![Profile](docs/profile.png) | ![Back](docs/back.png) | ![Wave](docs/gesture.png) |

These proofs come from the original rig in this repository. For a new character, start even earlier with an approved concept and consistent neutral views. Keep props out of the hands. Build locally or convert the views into a mesh, then inspect the rig and author the moves. Check a neutral and an extreme pose from four directions before committing to hundreds of frames.

[What I learned from the courier’s first 960 frames](docs/field-notes.md)

## Choose a budget

Measured from the included courier. Each tier covers a one-second walk, one second of idle at half rate and a one-second wave at one camera elevation. MiB are binary. WebP totals exclude metadata. Decoded estimates include padding and blank cells at four bytes per pixel.

| Tier | Views | Cell | Walk / idle / wave per view | Total | WebP MiB | All pages decoded MiB | Largest page MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Minimum | 4 | 128 | 8 / 4 / 8 | 80 | 0.20 | 5.32 | 0.53 |
| Medium | 8 | 192 | 12 / 6 / 12 | 240 | 1.00 | 35.17 | 1.76 |
| Best | 16 | 256 | 24 / 12 / 24 | 960 | 5.71 | 247.56 | 6.19 |

**Minimum** works for small map figures or four-way controls. Diagonal turns snap by up to 45°. **Medium** adds diagonals and is a useful starting point for free movement. **Best** gives smoother close-up turns and more temporal detail. It costs four times as many renders as medium. Inspect it at actual display size before shipping it.

For a fixed camera, cut the direction count first. The beacon uses one view, a closed still, an activation and a continuous loop. It takes 17, 25 or 49 snapshots. A second elevation doubles the batch for the clips it covers. Additional skins multiply it again. A sprite sheet is an atlas of frames, so it reduces file count without eliminating the underlying pixels.

## Rebuild the example

Tested with Blender 5.3, Python 3.12, Pillow 13 and Node 24. Blender supplies its own Python for scene work. The packer runs in your regular Python environment. Run from the repository root with Blender on PATH, or pass `--blender` followed by its full executable path.

```sh
python -m pip install -r requirements.txt
python plugins/turntable/skills/bake-25d/scripts/plan.py examples/courier.json
python tools/build.py --proof --tier best --out work/proof
python tools/build.py --tier medium --out work/medium
```

Open the generated `.blend` files to inspect the rig or edit a motion. The example uses transform hierarchies for rigid pieces. The renderer also accepts a scene with a keyed armature. Use a fresh output directory per build. The command checks sole markers, renders PNGs into `frames/` and writes WebP pages plus JSON and JavaScript manifests under `media/`. Use `--tier all` for the whole matrix. Preview new work in a copy of the demo by replacing the corresponding media folders. Render and compression results can vary slightly across machines.

## Trigger a move

```js
// After loading player.js and media/medium/courier/manifest.js
const dir = "media/medium/courier/";
const courier = new Turntable.Actor(Turntable.lookup(dir), dir, "idle");
function onGreeting() {
  if (courier.name !== "wave") courier.play("wave", "idle");
}
function paint(ctx, secondsSinceLastFrame, facingDegrees, reduced) {
  courier.advance(secondsSinceLastFrame, {reduced});
  return courier.draw(ctx, 200, 320, 192, facingDegrees, reduced);
}
```

Trigger on entry. Replaying a move on every update holds it at frame zero. The game owns progress and collision. The player just chooses pixels. Keep those responsibilities separate when an event can be skipped.

## Checks

```sh
python -B -m unittest discover -s tests
node --test tests/*.test.cjs
```

To package the plugin and the full toolkit from a clean checkout, run `python -B tools/package.py --out work/release` with a fresh destination. Both archives include the Codex and Claude Code catalogs. The plugin archive omits the demo media and build tools.

The Python checks decode all 1,371 snapshots across 93 pages, including padding and byte estimates. Meshy tests use local mocks. For browser checks with Playwright and Chromium available, run `node tests/browser.cjs`. Set `CHROME` to an installed browser executable if needed. The smoke test writes screenshots under `work/`. Test device memory, frame pacing and visual readability in the consuming app.

Run `node tests/controls.cjs` for the two host examples, including touch cancellation. To verify the optional WebGL path set `PIXI_JS` to an installed PixiJS v8 `dist/pixi.min.js` and run `node tests/pixi.cjs`. This checks the rendered pixels of the 12-frame walk. The toolkit does not bundle PixiJS or Three.js.

## Reuse

The pack compatibility work draws on [bake25d, MIT licensed](plugins/turntable/LICENSES/bake25d-MIT.txt). Its example assets are separate from this distribution.

The [MIT License](LICENSE) covers the code and original documentation. The courier, beacon and original example artwork are available under [CC0 1.0](plugins/turntable/ASSETS.md). The sample art uses no provider output. Separate app footage and third-party media are outside this dedication. Keep your inputs, task records, tokens, private art and signed download URLs outside distributed builds.
