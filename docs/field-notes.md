# What looks like 3D and only costs a rectangle to draw?

The little courier has a pack on its back. Turn it to the side and you can see exactly how far the pack sticks out. Turn it once more and the face disappears. The browser has no idea what a backpack is. It knows which rectangle to draw.

That distinction makes a useful production tool. I can spend time on a polished model, light it once, animate the parts in Blender, and send a much smaller collection of pictures to a 2D app. The hard part is deciding which pictures deserve to exist.

## Three seconds became 960 pictures

In Teolands, I counted 54 images for one unit’s full set of poses, camera tilts, depth maps and shadows. Every sheet is 2048 × 1024 pixels. At four bytes per pixel, loading the lot would take **432 MiB**. That’s a worst-case estimate. The game selects the tilt it needs. It’s why I now look at the biggest group of sheets that can be in memory together.

I tried three quality levels with the same courier. A second of walking, a second of breathing and a second of waving took 80 frames at the low end and 960 at the high end. You can compare them in [Signal Ridge](../demo/index.html).

The first surprising number was 5.71 MiB. That was the size of the high-quality character on disk. The second was 247.56 MiB. That was the estimated cost of decoding every padded sheet at once. In the demo the largest individual sheet at that quality is 6.19 MiB. Splitting by action and direction gives the player a choice about what to load.

The beacon was cheaper to improve. Nobody walks around to see its back in this scene. One camera was enough. The high tier needs 49 images for the whole object.

## The drawing can be part of the rig

One of our early character references showed a hero juggling. The model came back with a third arm. Now I ask for empty hands, even if the whole point of the character is what they carry. I can attach a prop later, once I know where the hand goes.

Some details are allowed to change when a model turns. Other details carry meaning. Suppose the player has to light six windows one by one. A beautiful model with seven windows ruins that interaction. I would keep the building as a mesh, define six window masks, and light them from application state. The same trick works with spots on wings or rings along a flexible arm.

For an asymmetric character, check which hand holds the prop before mirroring anything. It can take longer to explain why an item teleports across a body than to render the missing directions.

## An exercise taught me how to check a walk

A pose can look convincing at both endpoints while the hand moves through its support halfway between. A fitness animation makes this painfully obvious. Label the contact, sample the interval and measure the drift. Then watch the movement from a second angle.

A walk adds a wrinkle. The planted foot moves backward relative to the body while the body moves forward in the world. The two distances should cancel. In this example I first checked the wrong foot during the support phase. The test reported a drift of 1.76 scene units, an entire stride. Checking the correct foot brought the error below 0.007. That is a more useful conversation than asking whether the walk feels a bit slippery.

## The cheapest camera move

Turn on Walk and face right. Switch parallax off and back on. The mountain range moves at a tenth of the ground rate, the next ridge at three tenths, and the foreground grass at 1.4 times the ground rate. The same pictures suddenly have distance between them.

The important limit is that nothing decorative decides where the player is. The trigger belongs to the world. The camera, the shadow and the sprite describe it.

If I were starting another character tomorrow, I would begin with eight pictures. Four directions, one neutral pose and one extreme. If those work on a small screen, then I would earn the next 952.
