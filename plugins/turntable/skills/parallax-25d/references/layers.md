# Layer plan

Agree on the camera pitch, horizon, ground line and light direction before generating plates. Use the same dimensions for aligned plates. The sky can be opaque. Each nearer plate needs real alpha where the farther one should show. Ask for each plate separately, with the same horizon and palette. Remove duplicate shadows, characters or props from noninteractive art.

| Layer | Example factor | Art direction |
| --- | ---: | --- |
| Sky | 0 | Broad gradient and a single sun |
| Peaks | 0.1 | Distant silhouette, muted edges |
| Ridge | 0.3 | Trees and valleys with low contrast |
| Woods | 0.55 | Distinct trunks, leave actor silhouette clear |
| Near trees | 0.77 | Frame the edges |
| Terrain and actors | 1 | Shadows, target points, footprints and interactions |
| Foreground | 1.4 | Occasional blades or branches, no essential information |
| HUD | screen space | Controls stay independent of the camera |

For travel D either way, provide at least ceil(abs(D × factor)) extra pixels on **each** side of a nonrepeating plate. At 200 px of travel, a 0.3 ridge needs 60 px per side. For endless travel use seamless tiles. Check both edges side by side in an offset view. Repeated art can have visible seams even when the coordinates have no gaps.

Load the classic script `scripts/layers.js` before your scene. Its helper takes a camera position, layer factor, tile width, viewport width and depth switch in logical pixels.

```js
function drawPlate(ctx, image, cameraX, factor, viewportWidth, parallax) {
  for (const x of TurntableLayers.origins(cameraX, factor, image.width, viewportWidth, parallax)) {
    ctx.drawImage(image, x, 0);
  }
}
```

Precompose static art into a canvas at the intended display resolution. For high-DPI screens set the backing scale separately. Draw far to near. Place an actor at world X minus camera X, then subtract its anchor times its rendered size. For hit testing add the camera back to a logical pointer position. Keep the sky fixed when switching depth off. The helper moves the other layers uniformly at factor 1 in that mode.

For restrained ambient motion, clamp decorative pointer offsets and cap elapsed time after tab suspension. Honor reduced motion by disabling decorative drift and parallax where appropriate while leaving essential controls available. Compare screenshot pairs at zero, negative and positive camera positions. Confirm foreground never hides essential controls, seams do not flash, and clicks stay on the same world target.
