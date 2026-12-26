# Corridor recovery and re-entry

A one-episode Gazebo extension for the interrupted guided_20261223_170637 inspection. Keep the original tagged simulation and mapping uninterrupted. Do not run after reset or on hardware. Requires ROS Jazzy, NumPy, both local Ollama vision models, the unchanged original archive under outputs/robotics/unitree_go2 and sibling inspection_v3_1 and inspection_resume packages.

## Lab only

Place corridor_reentry beside those two folders. Keep the four existing services running. In this directory run python3 -B test_entry.py and bash entry.sh dry. Dry checks current lidar and pose and sends zero commands only. Review ENTRY and ENTRY DRY_NO_MOTION. Stop on any error or unexpected scene. Only in the same isolated simulation after reviewing dry output, bash entry.sh live and SIM authorize a short forward segment followed by VLM inspection. Ctrl+C interrupts. Live rechecks the scene. The existing 0.40 m admission test is reapplied after settling. A failed gate stops the attempt.

The printed output directory contains entry.log and restored A. Live writes onboard.zip at the Transfer path including partial attempts. Check status and actual B and C files. Preserve the parent and record this as a continuation.

## Offline evidence

Eight tests passed. The five stored probe frames had minimum forward x between 1.242 and 1.249 m within a 1.10 m wide strip. At the representative route pose the predicted 0.18 m segment reduced waypoint distance from 0.408 to 0.333 m. This is a geometric prediction. The probe does not establish current clearance or detect every low obstacle or drop. Test live sensing before attempting motion. No Gazebo movement has been validated on the laptop.

## Rejected cloud diagnostics

The resume_oi25pfj5 trial aborted before B and C. Four logged samples span 0.169 s. The rejected cloud was absent. The updated guard requests zero velocity before saving blocked_cloud.npz in the new output directory. In live mode the existing bundle includes this file. Dry mode leaves it in the output directory. Run python3 -B test_entry.py and bash entry.sh dry first. Nine offline tests passed. Inspect any rejected frame before further motion. No thresholds changed. Live capture is untested.

## Single rear return hold

Trial resume_ybet6ea0 ended ABORTED with A only. One of 7040 finite returns measured 0.48866 m behind and left of the sensor. The forward strip contained 397 points. The source of the return is unknown. The updated runner commands zero and may wait once during forward entry for two distinct clear clouds. A persistent or recurrent fault aborts. The initial stationary check remains strict. See hold_cloud.npz for the first held frame and blocked_cloud.npz for a rejected cloud.

Use the same dependencies and dry procedure above. Eleven offline tests passed. Replaying the saved cloud triggered a hold and repeating it with a synthetic later timestamp raised an error. Real subsequent frames were unavailable. Verify dry first and evaluate live only in the original isolated Gazebo session. Check B and C independently before claiming completion.

## Compact pair update

The previous singleton rule aborted resume_3d5fgu4u with A only. Two returns triggered the guard. Use the same dependencies, original Gazebo session and dry procedure above. A compact rear pair may now trigger the same one-time zero-command hold. Neither point is removed. Review entry.log, hold_cloud.npz if present and status.json after live operation. A repeated fault still aborts.

Thirteen offline tests passed. Both recorded blocked clouds requested a hold in replay and aborted on synthetic repetition 100 ms later. No subsequent real frames were available. Next verify timing in simulation. The pair thresholds are scene-specific and do not identify the robot body.
