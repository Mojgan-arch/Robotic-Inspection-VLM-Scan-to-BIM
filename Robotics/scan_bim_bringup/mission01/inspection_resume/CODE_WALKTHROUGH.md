# Implementation walkthrough

Use the lab-only setup in README. resume.sh sets the same ROS domain, localhost discovery and Gazebo partition as V3.1. The extension adapts the V3.1 navigator and tracker. ROS supplies timestamped transforms, sensor callbacks and zero Twist messages. The sibling package supplies the guide, obstacle checks, camera interpretation and local VLM assessment.

1. restore(root) checks the source archive digest, creates an isolated parent and copies the original A, evidence, preflight and decision context. The new child directory preserves the episode name.
2. anchor(dest,mount,start) reconstructs the nominal route alignment. check_pose rejects inconsistent time, position, yaw or corridor distance.
3. stable(sample,spin,zero,clock=time.monotonic) requires a stationary sequence. read permits at most three bounded holds for stale odometry. A recovered drive raises Replan before issuing another nonzero command. Other faults remain blocking.
4. navigate restores the last CHECK and queries the model again. The interrupted turn is never blindly replayed. A new CHECK advances the label.

~~~python
history, evidence = recovery.load(dest)
~~~

~~~python
label = "scan_" + "ABCD"[sum(h["action"]=="CHECK" for h in history)-1]
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Evidence integrity | Archive digest and history | recovery.py | restore, load | 12–38 | hashlib, zipfile
Rigid alignment | Remove camera mount and solve heading | recovery.py | base, anchor | 41–68 | NumPy, math
Temporal consistency | Advancing sensor samples | recovery.py | stamps, stable | 71–106 | Python
Continuity | Distance and wrapped angle | recovery.py | check_pose | 109–115 | math
Stale sensor response | Zero, settle and replan | resume_drive.py | main, read, drive | 115–187 | rclpy
Startup alignment | Live TF and saved route | resume_drive.py | main | 329–347 | tf2_ros
Station index | Count checks and validate captures | resume.py | navigate | 155–200 | NumPy, VLM

Run python3 -B test_recovery.py and python3 -B test_sequence.py in the installed layout. The second test uses mock sensor and model callbacks in a temporary directory. Five checks and the sequence fixture passed offline. The live test and assessment of drift remain pending.
