# Stage 5.1 | Forward gait and camera views

This stage produces a synthetic portfolio replay. Keep the edited poses, animation and renders separate from inspection evidence and evaluation. Original Stage 5 files remain intact.

## Lab workflow

Extract the deployment ZIP into blender/05_1_forward beside 05_walk. Run bash run.sh. The wrapper selects the newest Hall_Go2_Walk.blend inside 05_walk/Walk_* unless WALK_SOURCE specifies another absolute path. Blender 5.3 with Cycles reads the packaged walk.csv and walk.json. No ROS runtime, original lab archive or extra installation is needed on this machine.

After VIEWS READY open Views_*/WholeHall.blend for a fixed plan view with a cyan position ring or Rear.blend for a trailing view. Press Space in the viewport. The source camera markers are detached while the named stops remain. Review the two PNG files at frame 1445 and check all turns during playback. Each file has an independent PNG sequence path. The script only renders two stills. Allow sufficient disk space before rendering animation. A video requires later encoding. The viewport and rendered output use different shading.

## Reproduce the offline experiment

From the repository stage folder with Python 3, NumPy, the sibling hall, Go2 and walk modules and original Stage 5 outputs, run

    python -B forward.py ARCHIVE
    python -B verify.py ARCHIVE

Supply the pinned lab ZIP as ARCHIVE. The outputs/blender_forward directory receives the new walk.csv and walk.json. Deployment includes the unmodified Stage 5 animate_walk.py helper.

## Scope of verification

Offline tests found zero reverse increments across 1994 continuous frame transitions, with the resume cut excluded. Maximum and median planar deviations from Stage 5 were 0.24730 and 0.10228 m. All three 72-frame stops were preserved. The rear centre ray cleared 20 building meshes at 1996 poses. This does not certify the image edges, robot collisions or physical feasibility. Blender previews are pending. Review framing before video production and use the original data for scientific comparisons.
