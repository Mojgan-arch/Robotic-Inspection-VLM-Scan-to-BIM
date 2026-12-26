# Implementation walkthrough

Run entry.sh dry as described in README. The launcher selects the existing local simulation domain. run_entry.py adapts the resume tracker and imports its navigator. recovery.restore checks the archive digest and preserves A. ROS supplies current pose, TF, IMU, scan and point cloud messages. The custom entry module proposes a bounded segment without using evaluation truth or a VLM translation command.

1. Reconstruct the route frame and settle the stationary pose.
2. Check both lidars on the live simulation. The point cloud is assumed to face forward in the Velodyne frame.
3. In live mode only, execute a single segment with a six-second timeout and stop in the cleanup branch. In dry mode return before motion.
4. Settle again, restore the standard corridor check and return to the existing VLM loop to seek B and C.

~~~python
radius=min(cloud_clear,clearance(*beams(scan),0.))
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Waypoint distance and search | Sample straight candidates | entry.py | corridor, plan | 7Ã¢â‚¬â€œ27 | NumPy
Forward strip | Filter finite lidar points | entry.py | free | 30Ã¢â‚¬â€œ45 | NumPy
Motion projection | Bound heading and displacement | entry.py | motion | 48Ã¢â‚¬â€œ57 | math
Time and clearance limits | Check before each command | entry.py | execute | 60Ã¢â‚¬â€œ95 | Python
Sensor integration and handoff | Fresh cloud and pose check | run_entry.py | main, observe | 354Ã¢â‚¬â€œ396 | ROS Jazzy

Eight offline tests cover dry operation, simulated progress, path closure, reset, drift, near returns, region and orientation. The next step is a lab dry check. Model choice and physical tracking in Gazebo remain untested.


## Rejected cloud diagnostics

free(points) lists every failed condition. The observe() callback requests a stop and saves XYZ, scan, timestamps, pose and tilt before propagating the fault. test_entry.py lines 54Ã¢â‚¬â€œ59 exercise all three reasons. Nine tests passed offline. Next verify recording under ROS Jazzy.

## Hold integration

After the first forward command, observe() repeats frame() while the custom Hold.check(self,points,stamp,moving,halt) returns None. ROS provides timestamps and Twist publication. NumPy checks the full cloud again on each new stamp. The callback requests zero before diagnostic recording. Motion and clock checks still run before another forward command.

~~~python
cloud_clear=hold.check(pts,ct,moving,lambda: pub.publish(Twist()))
~~~

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Rear candidate | Count near returns | entry.py | isolated_rear | 48â€“54 | NumPy
Distinct clear times | One hold per attempt | entry.py | Hold | 57â€“82 | Python
Zero command and acquisition | Poll bounded observations | run_entry.py | observe, frame, forward | 356â€“398 | ROS Jazzy

Run python3 -B test_entry.py. Eleven tests passed offline including duplicate frames and repeated faults. Next verify callback timing in Gazebo. See README for inputs and diagnostic files.

## Compact pair update

The original count check rejected both returns together before the hold could start. isolated_rear(points) now passes exactly two eligible rows to compact_pair(pair). NumPy calculates separation and bearing spread. Hold.check still requires two new clean observations. ROS publication and capture remain unchanged.

~~~python
and (near.sum()==1 or compact_pair(q[near])))
~~~

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Pair separation and bearing | Euclidean norm and angular span | entry.py | compact_pair | 58–61 | NumPy
Temporal and spatial rejection | Synthetic frames and boundary cases | test_entry.py | test_pair, test_pair_limits | 90–114 | unittest

Run python3 -B test_entry.py. All 13 tests passed. Replay checks are described in README. The lab dry check cannot exercise a moving hold.
