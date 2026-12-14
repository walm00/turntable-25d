# Turntable for Claude Code and Codex

Extract either distribution to a permanent local folder. Open a terminal in the folder containing `plugins/`, `.agents/` and `.claude-plugin/`. Some file managers hide the two dot folders. Install from just one copy. Both downloads include the same nine skills. The larger one adds a browser demo, example Blender source, tests and packaging tools.

## Claude Code

To try the plugin for a single session, run the following from the extracted root.

```sh
claude --plugin-dir ./plugins/turntable
```

For a persistent installation, use the local marketplace instead. Keep the trailing slash after the dot.

```sh
claude plugin install turntable --marketplace ./
claude plugin details turntable@turntable-tools
```

Restart Claude Code and type `/turntable:` to see the nine commands. Start with `/turntable:turntable-25d Plan a local walking character. Use existing art and no online services.` For an individual task, try `/turntable:meshy-25d Compare the two included greeting records offline. Do not fetch any previews.`

If your CLI lacks the one-step install, add the catalog with `claude plugin marketplace add ./`, then use `claude plugin install turntable@turntable-tools`. See [Claude Code plugins](https://code.claude.com/docs/en/plugins) and [local marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).

## Codex

```sh
codex plugin marketplace add .
codex plugin add turntable@turntable-tools
codex plugin list --marketplace turntable-tools --json
```

Look for an installed and enabled `turntable` entry. Open a fresh session and select `turntable:turntable-25d` from the skills picker. Choose `turntable:bake-25d` for sprite budgets or `turntable:parallax-25d` for scenery. See the [Codex packaging guide](https://developers.openai.com/plugins/build/plugins).

## Offline check for either host

For an existing app or game, use `turntable:integrate-25d` to [choose the renderer](../plugins/turntable/skills/integrate-25d/references/rendering.md) and [connect real controls](../plugins/turntable/skills/integrate-25d/references/host.md). Ask it to trace one input to an animation and verify what happens on interruption or exit.

Ask the bake skill to plan a one-second looping walk at eight headings and medium quality. Expect **96 snapshots**. You can independently check the included input from the extracted root with just Python.

```sh
python plugins/turntable/skills/bake-25d/scripts/plan.py plugins/turntable/skills/bake-25d/references/walk.json
```

In an installed session, scripts live beside the skill instructions in the plugin cache. The current directory is your project. Give the agent project paths for output. Avoid installing separate copies of the same skills alongside the plugin.

## Optional dependencies

- Python and Pillow handle image verification and sprite packing. Run `python -m pip install -r plugins/turntable/requirements.txt` in your chosen Python environment.
- Blender runs the 3D steps. The [setup guide](../plugins/turntable/skills/blender-25d/references/setup.md) covers background use and an optional live bridge. The plugin does not start a server.
- Either host can work from existing art and Blender. For image creation in Claude Code, use the direct [Gateway presets](../plugins/turntable/skills/images-25d/references/providers.md) with an authorized Gateway credential. Only the optional Astra mode starts Codex CLI.
- [Meshy](../plugins/turntable/skills/meshy-25d/references/api.md) is optional. Its local sample runs without a key. Creating hosted assets requires credentials and an explicit submit option. Keep tokens out of plugin files and source control.

## Maintenance

Keep the registered directory while using it as a local source. When changing releases, update the plugin version in both manifests together. To uninstall, run the pair for the relevant host. Only remove the marketplace if you no longer use it.

```sh
claude plugin uninstall turntable@turntable-tools
claude plugin marketplace remove turntable-tools
```

```sh
codex plugin remove turntable@turntable-tools
codex plugin marketplace remove turntable-tools
```
