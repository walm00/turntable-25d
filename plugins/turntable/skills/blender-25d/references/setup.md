# Blender setup and inspection

## Repeatable local path

Install [Blender](https://www.blender.org/download/) for the host. This workflow was exercised with 5.3. Use a Blender executable on PATH or substitute its full path. In PowerShell, run `& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --version` if installed there. On macOS check `/Applications/Blender.app/Contents/MacOS/Blender`. On Linux use `command -v blender`. Run the following in the skill directory, supplying your own paths.

```sh
blender --version
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/scene_report.py -- --glb actor.glb --save imported.blend --json imported.json
blender -b --factory-startup --disable-autoexec imported.blend --python-exit-code 1 -P scripts/scene_report.py -- --json reopened.json
```

The [Blender Python API](https://docs.blender.org/api/current/info_overview.html) runs inside Blender. Arguments after the double dash belong to the script. Existing directories and new output filenames are required. The import operation clears the startup scene only inside a fresh background process. Use trusted input files. Disabling automatic execution can leave scripted drivers inactive, so inspect any driver-dependent artwork separately. Do not silently relax the setting.

Check both JSON reports. A single actor may use many meshes. Expect a nonzero mesh count, matching source and reopened action ranges, the intended active tracks, and no missing images. Armature data gives rest bone heads in world coordinates. An articulated object can be animated without an armature. Match frame rate to clip timing and inspect the first, middle and last frame in the viewport. For multiple clips check each action in the Action Editor or NLA tracks. Avoid double playback from both the active action and an overlapping strip.

## Optional interactive connection

The CLI works independently. For a live session, use the [Blender Lab MCP bridge](https://www.blender.org/lab/mcp-server/) and its matching client integration. These labels describe Blender Lab MCP 1.0.3. Other add-ons may be incompatible.

1. Install the matching bridge extension from its trusted distribution using Blender Preferences. Enable **MCP** in Add-ons. Save a copy of the scene before editing.
2. Expand the add-on preferences, verify the host and port, then choose **Start MCP Bridge Server**. Leave it on loopback. The observed default is localhost port 9876.
3. Enable the matching Blender MCP server in the assistant client using that distribution's setup instructions. Match both host and port. Restart the client if tool discovery is stale.
4. Ask for the blend file path and save status first, then collection and object summaries. Check the returned file is the one you intend to edit. For an unsaved file, confirm the active scene by object names. A list of installed tools does not prove a connection.
5. On connection refused, check that Blender is open, the add-on is enabled and its status says it is running. Check for a port mismatch or offline mode. If an interactive session is unnecessary use the commands above. Stop the bridge when finished.

## Scene preparation

Keep a separate source and working copy. Set Z up, face −Y for this toolkit, put the resting footprint at the origin and use one consistent unit scale. Normalize transforms before binding where possible. Applying transforms blindly to a bound armature can break a working action. Check texture embedding and normal direction, then remove unrelated renderable objects from the working scene. The sprite baker supplies camera and lights. Keep a consistent orthographic span across actions.

For rigid props put pivots at hinges and parent each moving part to its own pivot. For skin deformation, inspect weights at the largest bend before keying the full action. Test a contact marker and a socket through a complete move. Record the date, Blender version, input hash, source FPS and selected tracks outside the distributable sprite manifest.
