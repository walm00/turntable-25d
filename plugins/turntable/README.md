# Turntable 2.5D

I kept using the same animation workflow across three projects. A strategy game needed a walk cycle from eight directions. A kids’ game needed a tortoise that flinched at a wrong answer. My fitness app needed a little version of me doing bench dips.

I made the moves in 3D, rendered the angles each project needed and wired playback to the controls. **Turntable 2.5D** packages that workflow as nine skills for Claude Code and Codex.

If you’re starting from scratch, tell Turntable what the player should be able to do. If you already have a rig or sprite sheet, skip straight to [choosing a renderer](skills/integrate-25d/references/rendering.md) or [connecting your controls](skills/integrate-25d/references/host.md).

## Try it

For an existing sprite pack, the [camera and connector guide](skills/bake-25d/references/angles.md) covers Turntable manifests, bake25d v1 imports, TexturePacker-style exports and the offline angle viewer. The compatibility work draws on [bake25d](LICENSES/bake25d-MIT.txt).

From the extracted distribution root, use `claude plugin install turntable --marketplace ./` or run `codex plugin marketplace add .` followed by `codex plugin add turntable@turntable-tools`. For one Claude Code session, run `claude --plugin-dir ./plugins/turntable` from that same root. Keep the local marketplace folder in place for future refreshes.

| Host | Full workflow | Single task |
| --- | --- | --- |
| Claude Code | `/turntable:turntable-25d Plan a courier walk and a layered scene. Keep it local.` | `/turntable:bake-25d Budget an eight-way walk.` |
| Codex | `Use turntable:turntable-25d to plan a courier walk and a layered scene. Keep it local.` | `Use turntable:bake-25d to budget an eight-way walk.` |

Use the same syntax for any of the [skill folders](skills). If the host shows qualified names in its picker, select the Turntable entry. Install Python and Pillow for packing and provider tools. Blender is needed for 3D work. JavaScript playback uses Canvas. The plugin includes no startup hooks, background services, required accounts or bundled MCP server.

Use the loaded skill's directory to locate scripts and references. Write assets into your project. Keep the installed plugin cache unchanged. Choose existing artwork, local modeling or the optional Vercel AI Gateway for a Claude-only workflow. The optional Astra route requires Codex CLI. Meshy and Gateway submissions are opt-in and may cost money.

For an offline check, ask the bake specialist to plan a one-second eight-way walk at medium quality. Expect 96 snapshots. No paid job is required.

The full toolkit adds a playable demo and editable Blender examples. The [MIT License](LICENSE) covers the code. The original demonstration art is dedicated under [CC0 1.0](ASSETS.md).
