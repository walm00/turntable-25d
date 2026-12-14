# Author and test a clip

1. Block contact, extreme, recovery and return poses. Check the motion in profile and at 1× speed. A clip's library name is weak evidence of its actual movement.
2. Remove net root translation from a looping walk. Keep vertical weight shifts. Measure the world distance covered in one cycle. Animate the support foot backward by the distance the game will move forward. Use distance as the runtime clock. A hand gripping a prop should maintain a stable transform relative to its handle.
3. For a gesture, ease into anticipation and let the tip of an antenna trail the head. For a reaction, match the last pose to the exact phase of the receiving loop. For a transformation, check silhouette, palette, camera and the foot pivot together.
4. For a movement demonstration, write the intended contacts for each interval. For example, on a grounded knee bend inspect a standing pose, midpoint, deepest position, return and both feet throughout. Pin soles, check wrist-to-handle offsets, segment lengths, floor penetration, and occlusion from front and side. Scrub between keys. Have a qualified reviewer validate instructional movement. A mathematical pass only establishes the tested constraints.

A marker can be a named empty parented to a bone. Track the sole at ground height rather than the ankle. For a flat planted contact, omit travel. For a moving grip, place markers at both contact points and use the handle marker as target. This checks drift of the initial offset, so verify the initial alignment separately.

```json
{"samples":121,"pins":[
  {"marker":"LeftSole","range":[10,34],"floor":0,"tolerance":0.002},
  {"marker":"Grip","target":"Handle","range":[10,58],"tolerance":0.001}
]}
```

Tolerances are in scene units. With one unit per meter the first tolerance is 2 mm. Run `blender -b --disable-autoexec actor.blend --python-exit-code 1 -P scripts/contacts.py -- pins.json`. Inspect the mesh too. A marker can stay planted while the toes of a badly weighted shoe pass through the floor.
