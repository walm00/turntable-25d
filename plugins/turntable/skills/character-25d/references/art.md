# From a drawing to a production asset

## Choose what needs depth

| Subject | First approach | What to check |
| --- | --- | --- |
| Walking character | Skinned mesh, planted walk cycle, attached props | Silhouette from behind, knees, hand ownership, root drift |
| Machine or toy | Parent rigid pieces to pivots | Hinge axes, overlap, antenna clearance, whether the base moves |
| Creature | Inspect actual bone positions, then author animal poses | Extra joints may have misleading names. Check blinking and spine deformation |
| Boss with countable markings | Mesh core, painted bending panels, procedural rings | Count every mark in the important pose. Reuse UVs for a second skin |
| Instructional exercise | Parametric joints and contacts, optionally vector playback | Stable lengths, planted hands/feet, equipment alignment, review from multiple views |

If only a lid opens, animate the lid. Keep a painted wing with a meaningful pattern on a subdivided, bending surface. Use curves with repeated elements at controlled parameters for a fixed number of rings. Keep shared topology between color states and drive a mask to reveal them.

## Art approval

Write a short design record with author, usage rights, reference files, palette, silhouette, prop side, relative heights and which details the viewer must recognize. One possible first prompt for a new design follows.

> A small weather station courier with a saffron rounded helmet, two vertical cyan visor lights, a single red aerial and a square jade pack. Neutral three-quarter studio view, full figure, generous margin, empty hands away from torso, level feet, broad matte shapes, plain background, no lettering or cast shadow.

Pick a silhouette at game size first. Use the approved image as the reference for each orthographic front, profile and rear view. Lock scale, lens, palette and lighting. Keep appendages separate, both legs visible, and creatures' four paws apart. Export individual full views. A crowded sheet can grow extra limbs. Model props separately. A one-sided badge is a useful mirror test.

For an object, draw closed and open states on the same baseline. Change one moving assembly at a time. Mark the pivot in a review overlay and remove annotations from model inputs.

## Model and rig routes

**Local.** Block the design out in Blender. Apply consistent units and object scale before rigging. Parent rigid parts to empties at their actual axes. For flexible areas, place joints, bind mesh weights, then inspect an exaggerated bend for collapsing elbows or stray vertices. Attach props to sockets. Keep an unmodified source file and a copy with animation.

For a hosted model, hand off the separate views, target scale, body type and topology budget to the Meshy step. For a local asset or GLB, inspect the imported scene, action tracks and deformation before approving a rig. A reference image alone cannot establish that its joints bend correctly.
