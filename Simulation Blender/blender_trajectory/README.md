# Stage 4 | Go2 trajectory reconstruction

Turn the original and resumed Pump 01 logs into reviewable planar motion. This is a presentation replay of estimated odometry. Keep it separate from truth, inspection evidence and accuracy measurement.

## Laptop reproduction

From this repository directory run the following using Python 3 and NumPy. Replace ARCHIVE with the verified Go2_Final_Lab_Backup_20261225_183116.zip path.

    python -B prepare.py ARCHIVE
    python -B test_track.py ARCHIVE
    python -B route.py

The source is guided_20261223_170637 and its resume_0bm2glkz continuation. The program checks the archive digest, last saved row, shared A file and D455 timestamps. outputs/blender_trajectory receives track.csv, timeline.json and route.svg. Keep the CSV and JSON beside animate.py for deployment.

## Lab playback

Extract the deployment ZIP into blender/04_trajectory alongside 03_1_realism. Run bash run.sh. Blender 5.3 with Cycles reads the newest Stage 3.1 file. Set HALL_REALISM to override the source path. No ROS or lab archive is required at playback. Open Path_*/Hall_Go2_Path.blend and press Space in the viewport. The top camera follows the root until a fixed inspection view takes over. The three scan PNGs are synthetic witness views. Compare the pose and heading with the original capture records separately.

## Results and limitations

Four offline tests passed. 5242 original and 527 resumed rows produced 1996 frames at 24 fps (83.17 seconds). Sixfold motion, shortened gaps and 72-frame holds are editorial choices. A starts at 1604, the resume cut at 1690, B at 1730 and C at 1925. Each hold uses the last available pre-capture body estimate. Capture C occurs after the final telemetry row. The discontinuity is preserved with a cut. Height and leg angles remain fixed pending gait synthesis. No collision or ground truth validation is implied. Blender execution remains pending.
