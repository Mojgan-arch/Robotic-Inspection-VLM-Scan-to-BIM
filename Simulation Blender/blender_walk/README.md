# Stage 5 | Go2 walking animation and inverse kinematics

The mission supplies planar odometry. This presentation pass synthesizes twelve joint channels for a diagonal trot, reduces reverse drift and preserves the three capture poses. Do not feed this edited motion into evaluation or a robot controller.

## Lab playback

Extract the deployment ZIP into blender/05_walk alongside 04_trajectory. Run bash run.sh. Blender 5.3 with Cycles reads the most recently modified Path_*/Hall_Go2_Path.blend. To select a specific copy set HALL_PATH to its absolute path. No lab ZIP, ROS or additional packages are needed for playback.

Open Walk_*/Hall_Go2_Walk.blend after WALK READY. Play from frame 1 in camera view. Use Walk164.png to inspect the rendered side view. The camera moves with the root until the inspection marker. The original overhead camera remains available. Review frames 740 to 790 and 1390 to 1470 for drift and occlusion. The saved scene targets 1920 by 1080 PNG frames with 64 samples. Only one still is rendered automatically. Check free space before rendering a sequence.

## Laptop reproduction

From the repository stage folder with Python 3, NumPy, blender_go2/rig.py and Stage 4 outputs available, replace ARCHIVE with the pinned lab ZIP path.

    python -B gait.py ARCHIVE
    python -B test_walk.py ARCHIVE

outputs/blender_walk contains walk.csv (one row per frame, XY in metres, yaw and joints in radians) and walk.json (digest, source metadata, timing and markers). Keep both beside animate_walk.py when deploying.

## Measured scope

The offline check passed on 1996 integer frames. At least two lower leg meshes reached the flat plane within 0.01 mm each frame. Peak clearance was 43.00 mm. The median planar edit was 7.13 mm and the maximum was 90 mm. Summed backward increments fell from 2.290 to 0.452 m, excluding the resume cut. Short retreats remain. All three 72-frame holds were stationary. The pose at frame 164 already faced along travel. A global flip would invert the long approach.

These results describe a visual approximation. No joint telemetry, dynamics, obstacles, subframe contact or camera visibility were validated. Body height is fixed. The original mission clock remains in Stage 4. Review the lab render before adding sensor visualization.
